from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Good:
    id: int
    price: Decimal
    category_id: int
    exclude_from_promo_actions: bool
