import pytest

from orders.domain.services.promo_code import PromoCodeValidator
from orders.exceptions import PromoCodeAlreadyUsedByUser, PromoCodeExpired, PromoCodeMaxUsesReached
from tests.constants import NOW, PAST
from tests.factories import make_promo_code


def test_validate_passes_for_valid_promo() -> None:
    validator = PromoCodeValidator()

    validator.validate(promo_code=make_promo_code(), now=NOW, usage_count=0, count_user_usages=0)


def test_validate_raises_when_expired() -> None:
    validator = PromoCodeValidator()

    with pytest.raises(PromoCodeExpired, match="promo code expired"):
        validator.validate(promo_code=make_promo_code(expires_at=PAST), now=NOW, usage_count=0, count_user_usages=0)


def test_validate_raises_when_max_uses_reached() -> None:
    validator = PromoCodeValidator()

    with pytest.raises(PromoCodeMaxUsesReached, match="promo code max uses reached"):
        validator.validate(promo_code=make_promo_code(max_uses=1), now=NOW, usage_count=1, count_user_usages=0)


def test_validate_raises_when_already_used_by_user() -> None:
    validator = PromoCodeValidator()

    with pytest.raises(PromoCodeAlreadyUsedByUser, match="promo code already used by user"):
        validator.validate(promo_code=make_promo_code(), now=NOW, usage_count=0, count_user_usages=1)


def test_validate_usage_limit_raises_when_at_limit() -> None:
    validator = PromoCodeValidator()

    with pytest.raises(PromoCodeMaxUsesReached, match="promo code max uses reached"):
        validator.validate_usage_limit(usage_count=5, max_uses=5)
