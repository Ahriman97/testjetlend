from datetime import datetime

from orders.domain.entities.promo_code import PromoCode
from orders.exceptions import (
    PromoCodeAlreadyUsedByUser,
    PromoCodeExpired,
    PromoCodeMaxUsesReached,
)


class PromoCodeValidator:
    def validate(
        self,
        promo_code: PromoCode,
        now: datetime,
        usage_count: int,
        count_user_usages: int,
    ) -> None:
        if promo_code.expires_at <= now:
            raise PromoCodeExpired()
        self.validate_usage_limit(usage_count, promo_code.max_uses)
        if count_user_usages > 0:
            raise PromoCodeAlreadyUsedByUser()

    def validate_usage_limit(self, usage_count: int, max_uses: int) -> None:
        if usage_count >= max_uses:
            raise PromoCodeMaxUsesReached()
