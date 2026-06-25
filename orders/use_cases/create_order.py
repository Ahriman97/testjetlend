from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from orders.domain.entities.order import Order, OrderItemInput
from orders.domain.entities.promo_code import PromoCode
from orders.domain.entities.promo_code_usage import PromoCodeUsage
from orders.domain.ports.repositories import (
    GoodRepository,
    OrderRepository,
    PromoCodeRepository,
    PromoCodeUsageRepository,
    UserRepository,
)
from orders.domain.ports.unit_of_work import UnitOfWork
from orders.domain.services.order_pricing import OrderPricingService
from orders.domain.services.promo_code import PromoCodeValidator
from orders.exceptions import GoodNotFound


@dataclass(frozen=True)
class CreateOrderResult:
    user_id: int
    order_id: int
    goods: list[dict[str, object]]
    price: Decimal
    discount: Decimal
    total: Decimal


class CreateOrderUseCase:
    def __init__(
        self,
        user_repository: UserRepository,
        good_repository: GoodRepository,
        promo_code_repository: PromoCodeRepository,
        promo_code_usage_repository: PromoCodeUsageRepository,
        order_repository: OrderRepository,
        unit_of_work: UnitOfWork,
        pricing_service: OrderPricingService,
        promo_validator: PromoCodeValidator,
    ) -> None:
        self._user_repository = user_repository
        self._good_repository = good_repository
        self._promo_code_repository = promo_code_repository
        self._promo_code_usage_repository = promo_code_usage_repository
        self._order_repository = order_repository
        self._unit_of_work = unit_of_work
        self._pricing_service = pricing_service
        self._promo_validator = promo_validator

    def execute(
        self,
        user_id: int,
        items: list[OrderItemInput],
        promo_code: str | None,
        now: datetime,
    ) -> CreateOrderResult:
        self._user_repository.get_by(id=user_id)

        good_ids = list({item.good_id for item in items})
        goods_list = self._good_repository.find_by(id__in=good_ids)
        goods_by_id = {good.id: good for good in goods_list}
        if missing_good_ids := [good_id for good_id in good_ids if good_id not in goods_by_id]:
            raise GoodNotFound(missing_good_ids)

        promo_code_entity = self._get_or_none_promocode(promo_code)
        promo_usage_count = None
        if promo_code_entity is not None:
            promo_usage_count = len(self._promo_code_usage_repository.find_by(promo_code_id=promo_code_entity.id))
            self._promo_validator.validate(
                promo_code=promo_code_entity,
                now=now,
                usage_count=promo_usage_count,
                count_user_usages=len(
                    self._promo_code_usage_repository.find_by(user_id=user_id, promo_code_id=promo_code_entity.id)
                ),
            )

        pricing = self._pricing_service.calculate(items=items, goods_by_id=goods_by_id, promo_code=promo_code_entity)

        with self._unit_of_work:
            order = self._order_repository.save(
                Order(
                    user_id=user_id, items=pricing.items, price=pricing.price,
                    discount=pricing.discount, total=pricing.total,
                )
            )
            if promo_code_entity is not None:
                self._promo_validator.validate_usage_limit(promo_usage_count, promo_code_entity.max_uses)
                self._promo_code_usage_repository.save(
                    PromoCodeUsage(user_id=user_id, promo_code_id=promo_code_entity.id)
                )

        return CreateOrderResult(
            user_id=user_id,
            order_id=order.id,
            goods=[
                {
                    "good_id": line.good_id, "quantity": line.quantity, "price": line.price,
                    "discount": line.discount, "total": line.total,
                }
                for line in pricing.items
            ],
            price=pricing.price,
            discount=pricing.discount,
            total=pricing.total,
        )

    def _get_or_none_promocode(self, promo_code: str | None) -> PromoCode | None:
        if promo_code is None:
            return None
        return self._promo_code_repository.get_by(code=promo_code)
