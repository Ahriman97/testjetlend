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
    *,
    goods: dict[int, Good],
    order_repository: FakeOrderRepository,
    promo_code_usage_repository: FakePromoCodeUsageRepository,
    promo_code_repository: FakePromoCodeRepository,
    user_repository: FakeUserRepository,
) -> CreateOrderUseCase:
    return CreateOrderUseCase(
        user_repository=user_repository,
        good_repository=FakeGoodRepository(goods),
        promo_code_repository=promo_code_repository,
        promo_code_usage_repository=promo_code_usage_repository,
        order_repository=order_repository,
        unit_of_work=FakeUnitOfWork(),
        pricing_service=OrderPricingService(),
        promo_validator=PromoCodeValidator(),
    )


@pytest.mark.django_db
def test_execute_returns_result_without_promo(
    order_repository: FakeOrderRepository,
    promo_code_usage_repository: FakePromoCodeUsageRepository,
    promo_code_repository: FakePromoCodeRepository,
    user_repository: FakeUserRepository,
) -> None:
    price = Decimal("100")
    quantity = 2
    good = make_good(good_id=1, price=price)
    use_case = make_create_order_use_case(
        goods={good.id: good},
        order_repository=order_repository,
        promo_code_usage_repository=promo_code_usage_repository,
        promo_code_repository=promo_code_repository,
        user_repository=user_repository,
    )

    result = use_case.execute(
        user_id=1, items=[OrderItemInput(good_id=good.id, quantity=quantity)], promo_code=None, now=NOW
    )

    items = [Item(good_id=good.id, quantity=quantity, price=price, discount=Decimal("0"), total=Decimal("200"))]
    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=items,
        price=Decimal("200"),
        discount=Decimal("0"),
        total=Decimal("200"),
    )
    assert order_repository.orders == [
        Order(user_id=1, items=items, price=Decimal("200"), discount=Decimal("0"), total=Decimal("200"), id=1),
    ]
    assert promo_code_usage_repository.usages == []


@pytest.mark.django_db
def test_execute_saves_order_without_promo(
    order_repository: FakeOrderRepository,
    promo_code_usage_repository: FakePromoCodeUsageRepository,
    promo_code_repository: FakePromoCodeRepository,
    user_repository: FakeUserRepository,
) -> None:
    price = Decimal("100")
    quantity = 2
    good = make_good(good_id=1, price=price)
    use_case = make_create_order_use_case(
        goods={good.id: good},
        order_repository=order_repository,
        promo_code_usage_repository=promo_code_usage_repository,
        promo_code_repository=promo_code_repository,
        user_repository=user_repository,
    )

    result = use_case.execute(
        user_id=1, items=[OrderItemInput(good_id=good.id, quantity=quantity)], promo_code=None, now=NOW
    )

    items = [Item(good_id=good.id, quantity=quantity, price=price, discount=Decimal("0"), total=Decimal("200"))]
    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=items,
        price=Decimal("200"),
        discount=Decimal("0"),
        total=Decimal("200"),
    )
    assert order_repository.orders == [
        Order(user_id=1, items=items, price=Decimal("200"), discount=Decimal("0"), total=Decimal("200"), id=1),
    ]
    assert promo_code_usage_repository.usages == []


@pytest.mark.django_db
def test_execute_returns_result_with_promo(
    order_repository: FakeOrderRepository,
    promo_code_usage_repository: FakePromoCodeUsageRepository,
    user_repository: FakeUserRepository,
) -> None:
    price = Decimal("100")
    quantity = 1
    discount = Decimal("0.1")
    good = make_good(good_id=1, price=price)
    promo = make_promo_code(promo_id=5, code="SUMMER2025", discount=discount)
    use_case = make_create_order_use_case(
        goods={good.id: good},
        promo_code_repository=FakePromoCodeRepository({promo.id: promo}),
        order_repository=order_repository,
        promo_code_usage_repository=promo_code_usage_repository,
        user_repository=user_repository,
    )

    result = use_case.execute(
        user_id=1, items=[OrderItemInput(good_id=good.id, quantity=quantity)], promo_code=promo.code, now=NOW
    )

    items = [Item(good_id=good.id, quantity=quantity, price=price, discount=discount, total=Decimal("90"))]
    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=items,
        price=Decimal("100"),
        discount=discount,
        total=Decimal("90"),
    )
    assert order_repository.orders == [
        Order(user_id=1, items=items, price=Decimal("100"), discount=discount, total=Decimal("90"), id=1),
    ]
    assert promo_code_usage_repository.usages == [PromoCodeUsage(user_id=1, promo_code_id=promo.id, id=1)]


@pytest.mark.django_db
def test_execute_saves_order_with_promo(
    order_repository: FakeOrderRepository,
    promo_code_usage_repository: FakePromoCodeUsageRepository,
    user_repository: FakeUserRepository,
) -> None:
    price = Decimal("100")
    quantity = 1
    discount = Decimal("0.1")
    good = make_good(good_id=1, price=price)
    promo = make_promo_code(promo_id=5, code="SUMMER2025", discount=discount)
    use_case = make_create_order_use_case(
        goods={good.id: good},
        promo_code_repository=FakePromoCodeRepository({promo.id: promo}),
        order_repository=order_repository,
        promo_code_usage_repository=promo_code_usage_repository,
        user_repository=user_repository,
    )

    result = use_case.execute(
        user_id=1, items=[OrderItemInput(good_id=good.id, quantity=quantity)], promo_code=promo.code, now=NOW
    )

    items = [Item(good_id=good.id, quantity=quantity, price=price, discount=discount, total=Decimal("90"))]
    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=items,
        price=Decimal("100"),
        discount=discount,
        total=Decimal("90"),
    )
    assert order_repository.orders == [
        Order(user_id=1, items=items, price=Decimal("100"), discount=discount, total=Decimal("90"), id=1),
    ]
    assert promo_code_usage_repository.usages == [PromoCodeUsage(user_id=1, promo_code_id=promo.id, id=1)]


@pytest.mark.django_db
def test_execute_saves_promo_usage_with_promo(
    order_repository: FakeOrderRepository,
    promo_code_usage_repository: FakePromoCodeUsageRepository,
    user_repository: FakeUserRepository,
) -> None:
    price = Decimal("100")
    quantity = 1
    discount = Decimal("0.1")
    good = make_good(good_id=1, price=price)
    promo = make_promo_code(promo_id=5, code="SUMMER2025", discount=discount)
    use_case = make_create_order_use_case(
        goods={good.id: good},
        promo_code_repository=FakePromoCodeRepository({promo.id: promo}),
        order_repository=order_repository,
        promo_code_usage_repository=promo_code_usage_repository,
        user_repository=user_repository,
    )

    result = use_case.execute(
        user_id=1, items=[OrderItemInput(good_id=good.id, quantity=quantity)], promo_code=promo.code, now=NOW
    )

    items = [Item(good_id=good.id, quantity=quantity, price=price, discount=discount, total=Decimal("90"))]
    assert result == CreateOrderResult(
        user_id=1,
        order_id=1,
        goods=items,
        price=Decimal("100"),
        discount=discount,
        total=Decimal("90"),
    )
    assert order_repository.orders == [
        Order(user_id=1, items=items, price=Decimal("100"), discount=discount, total=Decimal("90"), id=1),
    ]
    assert promo_code_usage_repository.usages == [PromoCodeUsage(user_id=1, promo_code_id=promo.id, id=1)]


@pytest.mark.django_db
def test_execute_raises_good_not_found(
    order_repository: FakeOrderRepository,
    promo_code_usage_repository: FakePromoCodeUsageRepository,
    promo_code_repository: FakePromoCodeRepository,
    user_repository: FakeUserRepository,
) -> None:
    good = make_good(good_id=1)
    use_case = make_create_order_use_case(
        goods={good.id: good},
        order_repository=order_repository,
        promo_code_usage_repository=promo_code_usage_repository,
        promo_code_repository=promo_code_repository,
        user_repository=user_repository,
    )

    with pytest.raises(GoodNotFound, match="goods not found: 999"):
        use_case.execute(user_id=1, items=[OrderItemInput(good_id=999, quantity=1)], promo_code=None, now=NOW)

    assert order_repository.orders == []
    assert promo_code_usage_repository.usages == []


@pytest.mark.django_db
def test_execute_raises_promo_code_not_found(
    order_repository: FakeOrderRepository,
    promo_code_usage_repository: FakePromoCodeUsageRepository,
    promo_code_repository: FakePromoCodeRepository,
    user_repository: FakeUserRepository,
) -> None:
    good = make_good(good_id=1)
    use_case = make_create_order_use_case(
        goods={good.id: good},
        order_repository=order_repository,
        promo_code_usage_repository=promo_code_usage_repository,
        promo_code_repository=promo_code_repository,
        user_repository=user_repository,
    )

    with pytest.raises(PromoCodeNotFound, match="promo code not found: UNKNOWN"):
        use_case.execute(user_id=1, items=[OrderItemInput(good_id=good.id, quantity=1)], promo_code="UNKNOWN", now=NOW)

    assert order_repository.orders == []
    assert promo_code_usage_repository.usages == []


@pytest.mark.django_db
def test_execute_raises_user_not_found(
    order_repository: FakeOrderRepository,
    promo_code_usage_repository: FakePromoCodeUsageRepository,
    promo_code_repository: FakePromoCodeRepository,
) -> None:
    user = User(id=1)
    good = make_good(good_id=1)
    use_case = make_create_order_use_case(
        goods={good.id: good},
        order_repository=order_repository,
        promo_code_usage_repository=promo_code_usage_repository,
        promo_code_repository=promo_code_repository,
        user_repository=FakeUserRepository({user.id: user}),
    )

    with pytest.raises(UserNotFound, match="user with id 999 not found"):
        use_case.execute(user_id=999, items=[OrderItemInput(good_id=good.id, quantity=1)], promo_code=None, now=NOW)

    assert order_repository.orders == []
    assert promo_code_usage_repository.usages == []
