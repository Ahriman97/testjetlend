import pytest
from rest_framework.test import APIClient

from orders.models import Category, Good, PromoCode, User


@pytest.fixture
def client() -> APIClient:
    return APIClient()


@pytest.fixture
def user(db) -> User:
    return User.objects.create()


@pytest.fixture
def category(db) -> Category:
    return Category.objects.create(name="electronics")


@pytest.fixture
def other_category(db) -> Category:
    return Category.objects.create(name="books")


@pytest.fixture
def good(db, category) -> Good:
    return Good.objects.create(
        name="phone",
        price="100.00",
        category_id=category.id,
        exclude_from_promotions=False,
    )


@pytest.fixture
def excluded_good(db, category) -> Good:
    return Good.objects.create(
        name="gift card",
        price="50.00",
        category_id=category.id,
        exclude_from_promotions=True,
    )


@pytest.fixture
def promo_code(db) -> PromoCode:
    return PromoCode.objects.create(
        code="SUMMER2025",
        discount="0.1000",
        expires_at="2026-12-31T23:59:59Z",
        max_uses=10,
        category_id=None,
    )


@pytest.fixture
def category_promo_code(db, category) -> PromoCode:
    return PromoCode.objects.create(
        code="ELECTRONICS10",
        discount="0.1000",
        expires_at="2026-12-31T23:59:59Z",
        max_uses=10,
        category_id=category.id,
    )
