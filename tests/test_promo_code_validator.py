from datetime import UTC, datetime
from decimal import Decimal

import pytest

from orders.domain.entities.promo_code import PromoCode
from orders.domain.services.promo_code import PromoCodeValidator
from orders.exceptions import PromoCodeAlreadyUsedByUser, PromoCodeExpired, PromoCodeMaxUsesReached

NOW = datetime(2025, 6, 1, tzinfo=UTC)
FUTURE = datetime(2026, 12, 31, tzinfo=UTC)
PAST = datetime(2020, 1, 1, tzinfo=UTC)


def _promo(expires_at: datetime = FUTURE, max_uses: int = 10) -> PromoCode:
    return PromoCode(
        id=1, code="PROMO", discount=Decimal("0.1"), expires_at=expires_at, max_uses=max_uses, category_id=None
    )


def test_validate_passes_for_valid_promo() -> None:
    validator = PromoCodeValidator()

    validator.validate(promo_code=_promo(), now=NOW, usage_count=0, count_user_usages=0)


def test_validate_raises_when_expired() -> None:
    validator = PromoCodeValidator()

    with pytest.raises(PromoCodeExpired, match="promo code expired"):
        validator.validate(promo_code=_promo(expires_at=PAST), now=NOW, usage_count=0, count_user_usages=0)


def test_validate_raises_when_max_uses_reached() -> None:
    validator = PromoCodeValidator()

    with pytest.raises(PromoCodeMaxUsesReached, match="promo code max uses reached"):
        validator.validate(promo_code=_promo(max_uses=1), now=NOW, usage_count=1, count_user_usages=0)


def test_validate_raises_when_already_used_by_user() -> None:
    validator = PromoCodeValidator()

    with pytest.raises(PromoCodeAlreadyUsedByUser, match="promo code already used by user"):
        validator.validate(promo_code=_promo(), now=NOW, usage_count=0, count_user_usages=1)


def test_validate_usage_limit_raises_when_at_limit() -> None:
    validator = PromoCodeValidator()

    with pytest.raises(PromoCodeMaxUsesReached, match="promo code max uses reached"):
        validator.validate_usage_limit(usage_count=5, max_uses=5)
