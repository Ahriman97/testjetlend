from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True)
class PromoCode:
    id: int
    code: str
    discount: Decimal
    expires_at: datetime
    max_uses: int
    category_id: int | None
