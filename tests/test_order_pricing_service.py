from datetime import UTC, datetime
from decimal import Decimal

from orders.domain.entities.good import Good
from orders.domain.entities.order import Item, OrderItemInput
from orders.domain.entities.promo_code import PromoCode
from orders.domain.services.order_pricing import OrderPricingResult, OrderPricingService

NOW = datetime(2026, 1, 1, tzinfo=UTC)


def make_good(good_id: int = 1, price: str = "100", category_id: int = 10, exclude_from_promo_actions: bool = False) -> Good:
    return Good(
        id=good_id,
        price=Decimal(price),
        category_id=category_id,
        exclude_from_promo_actions=exclude_from_promo_actions,
    )


def make_promo_code(discount: str = "0.1", category_id: int | None = None) -> PromoCode:
    return PromoCode(
        id=1, code="PROMO", discount=Decimal(discount), expires_at=NOW, max_uses=10, category_id=category_id
    )


def test_calculate_without_promo_code() -> None:
    service = OrderPricingService()
    good = make_good()

    result = service.calculate(items=[OrderItemInput(good_id=1, quantity=2)], goods_by_id={1: good}, promo_code=None)

    assert result == OrderPricingResult(
        items=[Item(good_id=1, quantity=2, price=Decimal("100"), discount=Decimal("0"), total=Decimal("200"))],
        price=Decimal("200"),
        discount=Decimal("0"),
        total=Decimal("200"),
    )


def test_calculate_applies_promo_discount_to_item() -> None:
    service = OrderPricingService()
    good = make_good()

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=2)], goods_by_id={1: good}, promo_code=make_promo_code()
    )

    assert result == OrderPricingResult(
        items=[Item(good_id=1, quantity=2, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("180"))],
        price=Decimal("200"),
        discount=Decimal("0.1"),
        total=Decimal("180"),
    )


def test_calculate_applies_category_promo_when_category_matches() -> None:
    service = OrderPricingService()
    good = make_good(category_id=10)

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=1)], goods_by_id={1: good}, promo_code=make_promo_code(category_id=10)
    )

    assert result == OrderPricingResult(
        items=[Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("90"))],
        price=Decimal("100"),
        discount=Decimal("0.1"),
        total=Decimal("90"),
    )


def test_calculate_skips_category_promo_when_category_does_not_match() -> None:
    service = OrderPricingService()
    good = make_good(category_id=99)

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=1)], goods_by_id={1: good}, promo_code=make_promo_code(category_id=10)
    )

    assert result == OrderPricingResult(
        items=[Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0"), total=Decimal("100"))],
        price=Decimal("100"),
        discount=Decimal("0.1"),
        total=Decimal("100"),
    )


def test_calculate_sums_multiple_items_with_mixed_discounts() -> None:
    service = OrderPricingService()
    regular_good = make_good(good_id=1, price="100")
    excluded_good = make_good(good_id=2, price="50", exclude_from_promo_actions=True)

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=1), OrderItemInput(good_id=2, quantity=1)],
        goods_by_id={1: regular_good, 2: excluded_good},
        promo_code=make_promo_code(),
    )

    assert result == OrderPricingResult(
        items=[
            Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("90")),
            Item(good_id=2, quantity=1, price=Decimal("50"), discount=Decimal("0"), total=Decimal("50")),
        ],
        price=Decimal("150"),
        discount=Decimal("0.1"),
        total=Decimal("140"),
    )
