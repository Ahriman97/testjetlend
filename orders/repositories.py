from django.db import IntegrityError

from orders.domain.entities.good import Good
from orders.domain.entities.order import Order
from orders.domain.entities.promo_code import PromoCode
from orders.domain.entities.promo_code_usage import PromoCodeUsage
from orders.domain.entities.user import User
from orders.domain.ports.repositories import (
    GoodRepository,
    OrderRepository,
    PromoCodeRepository,
    PromoCodeUsageRepository,
    UserRepository,
)
from orders.exceptions import (
    GoodNotFound,
    PromoCodeAlreadyUsedByUser,
    PromoCodeNotFound,
    UserNotFound,
)
from orders.models import Good as GoodModel
from orders.models import Order as OrderModel
from orders.models import OrderItem as OrderItemModel
from orders.models import PromoCode as PromoCodeModel
from orders.models import PromoCodeUsage as PromoCodeUsageModel
from orders.models import User as UserModel


class DjangoUserRepository(UserRepository):
    def get_by(self, **attributes: object) -> User:
        try:
            model = UserModel.objects.get(**attributes)
        except UserModel.DoesNotExist as exc:
            user_id = attributes.get("id")
            raise UserNotFound(int(user_id)) from exc  # type: ignore[arg-type]
        return self._to_entity(model)

    def _to_entity(self, model: UserModel) -> User:
        return User(id=model.id)


class DjangoGoodRepository(GoodRepository):
    def find_by(self, **attributes: object) -> list[Good]:
        return [self._to_entity(model) for model in GoodModel.objects.filter(**attributes)]

    def get_by(self, **attributes: object) -> Good:
        try:
            model = GoodModel.objects.get(**attributes)
        except GoodModel.DoesNotExist as exc:
            good_id = attributes.get("id")
            raise GoodNotFound([int(good_id)]) from exc  # type: ignore[arg-type]
        return self._to_entity(model)

    def _to_entity(self, model: GoodModel) -> Good:
        return Good(
            id=model.id, price=model.price, category_id=model.category_id,
            exclude_from_promo_actions=model.exclude_from_promotions,
        )

class DjangoPromoCodeRepository(PromoCodeRepository):
    def get_by(self, **attributes: object) -> PromoCode:
        try:
            model = PromoCodeModel.objects.get(**attributes)
        except PromoCodeModel.DoesNotExist as exc:
            code = attributes.get("code")
            raise PromoCodeNotFound(str(code)) from exc
        return self._to_entity(model)

    def _to_entity(self, model: PromoCodeModel) -> PromoCode:
        return PromoCode(
            id=model.id, code=model.code, discount=model.discount, expires_at=model.expires_at,
            max_uses=model.max_uses, category_id=model.category_id,
        )

class DjangoPromoCodeUsageRepository(PromoCodeUsageRepository):
    def find_by(self, **attributes: object) -> list[PromoCodeUsage]:
        return [self._to_entity(model) for model in PromoCodeUsageModel.objects.filter(**attributes)]

    def save(self, usage: PromoCodeUsage) -> PromoCodeUsage:
        try:
            model = PromoCodeUsageModel.objects.create(
                user_id=usage.user_id,
                promo_code_id=usage.promo_code_id,
            )
        except IntegrityError as exc:
            raise PromoCodeAlreadyUsedByUser() from exc
        return self._to_entity(model)

    def _to_entity(self, model: PromoCodeUsageModel) -> PromoCodeUsage:
        return PromoCodeUsage(id=model.id, user_id=model.user_id, promo_code_id=model.promo_code_id)


class DjangoOrderRepository(OrderRepository):
    def save(self, order: Order) -> Order:
        order_model = OrderModel.objects.create(
            user_id=order.user_id, price=order.price, discount=order.discount, total=order.total
        )
        OrderItemModel.objects.bulk_create(
            [
                OrderItemModel(
                    order_id=order_model.id, good_id=item.good_id, quantity=item.quantity,
                    price=item.price, discount=item.discount, total=item.total,
                )
                for item in order.items
            ]
        )
        order.id = order_model.id
        return order
