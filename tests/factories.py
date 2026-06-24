from decimal import Decimal


def make_create_order_good_item(
    *,
    good_id: int = 1,
    quantity: int = 2,
    price: Decimal | str = "100",
    discount: Decimal | str = "0",
    total: Decimal | str = "200",
) -> dict[str, int | Decimal]:
    return {
        "good_id": good_id,
        "quantity": quantity,
        "price": Decimal(price),
        "discount": Decimal(discount),
        "total": Decimal(total),
    }


def make_create_order_request(
    *,
    user_id: int,
    good_id: int,
    quantity: int = 1,
    promo_code: str = "UNKNOWN",
    include_promo_code: bool = True,
) -> dict:
    payload: dict = {
        "user_id": user_id,
        "goods": [{"good_id": good_id, "quantity": quantity}],
    }
    if include_promo_code:
        payload["promo_code"] = promo_code
    return payload
