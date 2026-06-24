from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class OrderItemInput:
    good_id: int
    quantity: int


@dataclass(frozen=True)
class Item:
    good_id: int
    quantity: int
    price: Decimal
    discount: Decimal
    total: Decimal



@dataclass
class Order:
    user_id: int
    items: list[Item]
    price: Decimal
    discount: Decimal
    total: Decimal
    id: int | None = None
