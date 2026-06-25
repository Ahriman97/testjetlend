from decimal import Decimal

from orders.domain.entities.order import Item, OrderItemInput
from orders.domain.services.order_pricing import OrderPricingResult, OrderPricingService
from tests.factories import make_good, make_promo_code


def test_calculate_without_promo_code() -> None:
    service = OrderPricingService()
    good = make_good(good_id=1)

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=2)], goods_by_id={good.id: good}, promo_code=None
    )

    assert result == OrderPricingResult(
        items=[Item(good_id=1, quantity=2, price=Decimal("100"), discount=Decimal("0"), total=Decimal("200"))],
        price=Decimal("200"),
        discount=Decimal("0"),
        total=Decimal("200"),
    )


def test_calculate_applies_promo_discount_to_item() -> None:
    service = OrderPricingService()
    good = make_good(good_id=1)

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=2)],
        goods_by_id={good.id: good},
        promo_code=make_promo_code(),
    )

    assert result == OrderPricingResult(
        items=[Item(good_id=1, quantity=2, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("180"))],
        price=Decimal("200"),
        discount=Decimal("0.1"),
        total=Decimal("180"),
    )


def test_calculate_applies_category_promo_when_category_matches() -> None:
    service = OrderPricingService()
    good = make_good(good_id=1, category_id=10)

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=1)],
        goods_by_id={good.id: good},
        promo_code=make_promo_code(category_id=10),
    )

    assert result == OrderPricingResult(
        items=[Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("90"))],
        price=Decimal("100"),
        discount=Decimal("0.1"),
        total=Decimal("90"),
    )


def test_calculate_skips_category_promo_when_category_does_not_match() -> None:
    service = OrderPricingService()
    good = make_good(good_id=1, category_id=99)

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=1)],
        goods_by_id={good.id: good},
        promo_code=make_promo_code(category_id=10),
    )

    assert result == OrderPricingResult(
        items=[Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0"), total=Decimal("100"))],
        price=Decimal("100"),
        discount=Decimal("0"),
        total=Decimal("100"),
    )


def test_calculate_applies_category_promo_only_to_matching_items() -> None:
    service = OrderPricingService()
    electronics_good = make_good(good_id=1, price=Decimal("100"), category_id=10)
    books_good = make_good(good_id=2, price=Decimal("50"), category_id=99)

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=1), OrderItemInput(good_id=2, quantity=1)],
        goods_by_id={electronics_good.id: electronics_good, books_good.id: books_good},
        promo_code=make_promo_code(category_id=10),
    )

    assert result == OrderPricingResult(
        items=[
            Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("90")),
            Item(good_id=2, quantity=1, price=Decimal("50"), discount=Decimal("0"), total=Decimal("50")),
        ],
        price=Decimal("150"),
        discount=Decimal("10") / Decimal("150"),
        total=Decimal("140"),
    )


def test_calculate_sums_multiple_items_with_mixed_discounts() -> None:
    service = OrderPricingService()
    regular_good = make_good(good_id=1, price=Decimal("100"))
    excluded_good = make_good(good_id=2, price=Decimal("50"), exclude_from_promo_actions=True)

    result = service.calculate(
        items=[OrderItemInput(good_id=1, quantity=1), OrderItemInput(good_id=2, quantity=1)],
        goods_by_id={regular_good.id: regular_good, excluded_good.id: excluded_good},
        promo_code=make_promo_code(),
    )

    assert result == OrderPricingResult(
        items=[
            Item(good_id=1, quantity=1, price=Decimal("100"), discount=Decimal("0.1"), total=Decimal("90")),
            Item(good_id=2, quantity=1, price=Decimal("50"), discount=Decimal("0"), total=Decimal("50")),
        ],
        price=Decimal("150"),
        discount=Decimal("10") / Decimal("150"),
        total=Decimal("140"),
    )
