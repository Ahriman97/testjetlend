from dataclasses import dataclass


@dataclass
class PromoCodeUsage:
    user_id: int
    promo_code_id: int
    id: int | None = None
