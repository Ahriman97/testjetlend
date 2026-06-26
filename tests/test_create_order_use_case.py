from decimal import Decimal

import pytest

from orders.domain.entities.good import Good
from orders.domain.entities.order import Item, Order, OrderItemInput
from orders.domain.entities.promo_code_usage import PromoCodeUsage
from orders.domain.entities.user import User
from orders.domain.services.order_pricing import OrderPricingService
from orders.domain.services.promo_code import PromoCodeValidator
from orders.exceptions import GoodNotFound, PromoCodeNotFound, UserNotFound
from orders.use_cases.create_order import CreateOrderResult, CreateOrderUseCase
from tests.constants import NOW
from tests.factories import make_good, make_promo_code
from tests.fakes.repositories import (
    FakeGoodRepository,
    FakeOrderRepository,
    FakePromoCodeRepository,
    FakePromoCodeUsageRepository,
    FakeUserRepository,
)
from tests.fakes.unit_of_work import FakeUnitOfWork


def make_create_order_use_case(
    goods: dict[int, Good] | None = None,
    promo_code_repository: FakePromoCodeRepository | None = None,
    promo_code_usage_repository: FakePromoCodeUsageRepository | None = None,
    user_repository: FakeUserRepository | None = None,
    order_repository: FakeOrderRepository | None = None,
) -> CreateOrderUseCase:
    return CreateOrderUseCase(
        user_repository=user_repository or FakeUserRepository({1: User(id=1)}),
        good_repository=FakeGoodRepository(goods or {1: make_good(good_id=1)}),
        promo_code_repository=promo_code_repository or FakePromoCodeRepository(),
        promo_code_usage_repository=promo_code_usage_repository or FakePromoCodeUsageRepository(),
        order_repository=order_repository or FakeOrderRepository(),
        unit_of_work=FakeUnitOfWork(),
        pricing_service=OrderPricingService(),
        promo_validator=PromoCodeValidator(),
    )


@pytest.mark.django_db
def test_execute_returns_result_without_promo() -> None:
    use_case = make_create_order_use_case()

    result = use_case.execute(user_id=1, items=[OrderItemInput(good_id=1, quantity=2)], promo_code=None, now=NOW)

    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=[Item(good_id=1, quantity=2, price=Decimal("100"), discount=Decimal("0"), total=Decimal("200"))],
        price=Decimal("200"),
        discount=Decimal("0"),
        total=Decimal("200"),
    )


@pytest.mark.django_db
def test_execute_saves_order_without_promo() -> None:
    order_repository = FakeOrderRepository()
    use_case = make_create_order_use_case(order_repository=order_repository)

    result = use_case.execute(user_id=1, items=[OrderItemInput(good_id=1, quantity=2)], promo_code=None, now=NOW)

    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=[Item(good_id=1, quantity=2, price=Decimal("100"), discount=Decimal("0"), total=Decimal("200"))],
        price=Decimal("200"),
        discount=Decimal("0"),
        total=Decimal("200"),
    )
    assert order_repository.orders == [
        Order(
            user_id=1,
            items=[Item(good_id=1, quantity=2, price=Decimal("100"), discount=Decimal("0"), total=Decimal("200"))],
            price=Decimal("200"),
            discount=Decimal("0"),
            total=Decimal("200"),
            id=1,
        )
    ]


@pytest.mark.django_db
def test_execute_returns_result_with_promo() -> None:
    promo = make_promo_code(promo_id=5, code="SUMMER2025")
    use_case = make_create_order_use_case(promo_code_repository=FakePromoCodeRepository({promo.id: promo}))

    result = use_case.execute(
        user_id=1, items=[OrderItemInput(good_id=1, quantity=1)], promo_code="SUMMER2025", now=NOW
    )

    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=[Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("90"))],
        price=Decimal("100"),
        discount=Decimal("0.1"),
        total=Decimal("90"),
    )


@pytest.mark.django_db
def test_execute_saves_order_with_promo() -> None:
    promo = make_promo_code(promo_id=5, code="SUMMER2025")
    order_repository = FakeOrderRepository()
    use_case = make_create_order_use_case(
        promo_code_repository=FakePromoCodeRepository({promo.id: promo}), order_repository=order_repository
    )

    result = use_case.execute(
        user_id=1, items=[OrderItemInput(good_id=1, quantity=1)], promo_code="SUMMER2025", now=NOW
    )

    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=[Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("90"))],
        price=Decimal("100"),
        discount=Decimal("0.1"),
        total=Decimal("90"),
    )
    assert order_repository.orders == [
        Order(
            user_id=1,
            items=[Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("90"))],
            price=Decimal("100"),
            discount=Decimal("0.1"),
            total=Decimal("90"),
            id=1,
        )
    ]


@pytest.mark.django_db
def test_execute_saves_promo_usage_with_promo() -> None:
    promo = make_promo_code(promo_id=5, code="SUMMER2025")
    promo_usage_repository = FakePromoCodeUsageRepository()
    use_case = make_create_order_use_case(
        promo_code_repository=FakePromoCodeRepository({promo.id: promo}),
        promo_code_usage_repository=promo_usage_repository,
    )

    result = use_case.execute(
        user_id=1, items=[OrderItemInput(good_id=1, quantity=1)], promo_code="SUMMER2025", now=NOW
    )

    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=[Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("90"))],
        price=Decimal("100"),
        discount=Decimal("0.1"),
        total=Decimal("90"),
    )
    assert promo_usage_repository.usages == [PromoCodeUsage(user_id=1, promo_code_id=5, id=1)]


@pytest.mark.django_db
def test_execute_raises_good_not_found() -> None:
    good = make_good(good_id=1)
    use_case = make_create_order_use_case(goods={good.id: good})

    with pytest.raises(GoodNotFound, match="goods not found: 999"):
        use_case.execute(user_id=1, items=[OrderItemInput(good_id=999, quantity=1)], promo_code=None, now=NOW)


@pytest.mark.django_db
def test_execute_raises_promo_code_not_found() -> None:
    use_case = make_create_order_use_case(promo_code_repository=FakePromoCodeRepository())

    with pytest.raises(PromoCodeNotFound, match="promo code not found: UNKNOWN"):
        use_case.execute(user_id=1, items=[OrderItemInput(good_id=1, quantity=1)], promo_code="UNKNOWN", now=NOW)


@pytest.mark.django_db
def test_execute_raises_user_not_found() -> None:
    user = User(id=1)
    use_case = make_create_order_use_case(user_repository=FakeUserRepository({user.id: user}))

    with pytest.raises(UserNotFound, match="user with id 999 not found"):
        use_case.execute(user_id=999, items=[OrderItemInput(good_id=1, quantity=1)], promo_code=None, now=NOW)
