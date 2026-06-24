from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from django.db import IntegrityError, transaction

from orders.exceptions import (
    GoodNotFound,
    PromoCodeAlreadyUsedByUser,
    PromoCodeExpired,
    PromoCodeMaxUsesReached,
    PromoCodeNotFound,
    UserNotFound,
)
from orders.models import Good, Order, OrderItem, PromoCode, PromoCodeUsage, User


@dataclass(frozen=True)
class CreateOrderItemInput:
    good_id: int
    quantity: int


@dataclass(frozen=True)
class CreateOrderResult:
    user_id: int
    order_id: int
    goods: list[dict[str, object]]
    price: Decimal
    discount: Decimal
    total: Decimal


def create_order(
    user_id: int,
    items: list[CreateOrderItemInput],
    promo_code: str | None,
    now: datetime,
) -> CreateOrderResult:
    try:
        User.objects.get(id=user_id)
    except User.DoesNotExist as exc:
        raise UserNotFound(user_id) from exc

    good_ids = list({item.good_id for item in items})
    goods = list(Good.objects.filter(id__in=good_ids))
    goods_by_id = {good.id: good for good in goods}
    missing_good_ids = [good_id for good_id in good_ids if good_id not in goods_by_id]
    if missing_good_ids:
        raise GoodNotFound(missing_good_ids)

    promo = None
    if promo_code is not None:
        try:
            promo = PromoCode.objects.get(code=promo_code)
        except PromoCode.DoesNotExist as exc:
            raise PromoCodeNotFound(promo_code) from exc
        _validate_promo_code(promo, user_id, now)

    line_items: list[dict[str, object]] = []
    order_price = Decimal("0")
    order_total = Decimal("0")

    for item in items:
        good = goods_by_id[item.good_id]
        line_discount = _line_discount(good, promo)
        line_subtotal = good.price * item.quantity
        line_total = line_subtotal * (Decimal("1") - line_discount)
        line_items.append(
            {
                "good_id": good.id,
                "quantity": item.quantity,
                "price": good.price,
                "discount": line_discount,
                "total": line_total,
            }
        )
        order_price += line_subtotal
        order_total += line_total

    order_discount = promo.discount if promo is not None else Decimal("0")

    with transaction.atomic():
        order = Order.objects.create(
            user_id=user_id,
            price=order_price,
            discount=order_discount,
            total=order_total,
        )
        OrderItem.objects.bulk_create(
            [
                OrderItem(
                    order_id=order.id,
                    good_id=line["good_id"],
                    quantity=line["quantity"],
                    price=line["price"],
                    discount=line["discount"],
                    total=line["total"],
                )
                for line in line_items
            ]
        )
        if promo is not None:
            _register_promo_usage(user_id, promo.id, promo.max_uses)

    return CreateOrderResult(
        user_id=user_id,
        order_id=order.id,
        goods=line_items,
        price=order_price,
        discount=order_discount,
        total=order_total,
    )


def _validate_promo_code(promo: PromoCode, user_id: int, now: datetime) -> None:
    if promo.expires_at <= now:
        raise PromoCodeExpired()
    if _promo_usage_count(promo.id) >= promo.max_uses:
        raise PromoCodeMaxUsesReached()
    if PromoCodeUsage.objects.filter(user_id=user_id, promo_code_id=promo.id).exists():
        raise PromoCodeAlreadyUsedByUser()


def _register_promo_usage(user_id: int, promo_code_id: int, max_uses: int) -> None:
    if _promo_usage_count(promo_code_id) >= max_uses:
        raise PromoCodeMaxUsesReached()
    try:
        PromoCodeUsage.objects.create(user_id=user_id, promo_code_id=promo_code_id)
    except IntegrityError as exc:
        raise PromoCodeAlreadyUsedByUser() from exc


def _promo_usage_count(promo_code_id: int) -> int:
    return PromoCodeUsage.objects.filter(promo_code_id=promo_code_id).count()


def _line_discount(good: Good, promo: PromoCode | None) -> Decimal:
    if promo is None:
        return Decimal("0")
    if good.exclude_from_promotions:
        return Decimal("0")
    if promo.category_id is not None and good.category_id != promo.category_id:
        return Decimal("0")
    return promo.discount
