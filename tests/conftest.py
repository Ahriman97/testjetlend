import pytest
from rest_framework.test import APIClient

from orders.domain.entities.user import User
from orders.models import CategoryModel, GoodModel, PromoCodeModel, UserModel
from tests.fakes.repositories import (
    FakeOrderRepository,
    FakePromoCodeRepository,
    FakePromoCodeUsageRepository,
    FakeUserRepository,
)


@pytest.fixture
def client() -> APIClient:
    return APIClient()


@pytest.fixture
def user(db) -> UserModel:
    return UserModel.objects.create()


@pytest.fixture
def category(db) -> CategoryModel:
    return CategoryModel.objects.create(name="electronics")


@pytest.fixture
def other_category(db) -> CategoryModel:
    return CategoryModel.objects.create(name="books")


@pytest.fixture
def good(db, category) -> GoodModel:
    return GoodModel.objects.create(
        name="phone", price="100.00", category_id=category.id, exclude_from_promotions=False
    )


@pytest.fixture
def excluded_good(db, category) -> GoodModel:
    return GoodModel.objects.create(
        name="gift card", price="50.00", category_id=category.id, exclude_from_promotions=True
    )


@pytest.fixture
def promo_code(db) -> PromoCodeModel:
    return PromoCodeModel.objects.create(
        code="SUMMER2025", discount="0.1000", expires_at="2026-12-31T23:59:59Z", max_uses=10, category_id=None
    )


@pytest.fixture
def category_promo_code(db, category) -> PromoCodeModel:
    return PromoCodeModel.objects.create(
        code="ELECTRONICS10", discount="0.1000", expires_at="2026-12-31T23:59:59Z", max_uses=10, category_id=category.id
    )


@pytest.fixture
def order_repository() -> FakeOrderRepository:
    return FakeOrderRepository()


@pytest.fixture
def promo_code_usage_repository() -> FakePromoCodeUsageRepository:
    return FakePromoCodeUsageRepository()


@pytest.fixture
def promo_code_repository() -> FakePromoCodeRepository:
    return FakePromoCodeRepository()


@pytest.fixture
def user_repository() -> FakeUserRepository:
    return FakeUserRepository({1: User(id=1)})
