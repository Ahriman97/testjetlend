from datetime import datetime
from decimal import Decimal

from orders.domain.entities.good import Good
from orders.domain.entities.promo_code import PromoCode
from tests.constants import FUTURE


def make_good(
    good_id: int = 1,
    price: Decimal = Decimal("100"),
    category_id: int = 10,
    exclude_from_promo_actions: bool = False,
) -> Good:
    return Good(
        id=good_id,
        price=price,
        category_id=category_id,
        exclude_from_promo_actions=exclude_from_promo_actions,
    )


def make_promo_code(
    promo_id: int = 1,
    code: str = "PROMO",
    discount: Decimal = Decimal("0.1"),
    expires_at: datetime = FUTURE,
    max_uses: int = 10,
    category_id: int | None = None,
) -> PromoCode:
    return PromoCode(
        id=promo_id,
        code=code,
        discount=discount,
        expires_at=expires_at,
        max_uses=max_uses,
        category_id=category_id,
    )


def make_create_order_good_item(
    *,
    good_id: int = 1,
    quantity: int = 2,
    price: Decimal = Decimal("100"),
    discount: Decimal = Decimal("0"),
    total: Decimal = Decimal("200"),
) -> dict[str, int | Decimal]:
    return {
        "good_id": good_id,
        "quantity": quantity,
        "price": price,
        "discount": discount,
        "total": total,
    }


def make_create_order_request(user_id: int, good_id: int, quantity: int = 1, promo_code: str | None = None) -> dict:
    payload: dict = {"user_id": user_id, "goods": [{"good_id": good_id, "quantity": quantity}]}
    if promo_code is not None:
        payload["promo_code"] = promo_code
    return payload
