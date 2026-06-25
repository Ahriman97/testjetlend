from dataclasses import dataclass
from decimal import Decimal

from orders.domain.entities.good import Good
from orders.domain.entities.order import Item, OrderItemInput
from orders.domain.entities.promo_code import PromoCode


@dataclass(frozen=True)
class OrderPricingResult:
    items: list[Item]
    price: Decimal
    discount: Decimal
    total: Decimal


class OrderPricingService:
    def calculate(
        self,
        items: list[OrderItemInput],
        goods_by_id: dict[int, Good],
        promo_code: PromoCode | None,
    ) -> OrderPricingResult:
        order_items: list[Item] = []
        order_price = Decimal("0")
        order_total = Decimal("0")

        for line in items:
            good = goods_by_id[line.good_id]
            line_discount = self._item_discount(good, promo_code)
            line_subtotal = good.price * line.quantity
            line_total = line_subtotal * (Decimal("1") - line_discount)
            order_items.append(
                Item(
                    good_id=line.good_id, quantity=line.quantity, price=good.price,
                    discount=line_discount, total=line_total,
                )
            )
            order_price += line_subtotal
            order_total += line_total

        order_discount = Decimal("0")
        if order_price > 0:
            order_discount = (order_price - order_total) / order_price

        return OrderPricingResult(
            items=order_items,
            price=order_price,
            discount=order_discount,
            total=order_total,
        )

    def _item_discount(self, good: Good, promo_code: PromoCode | None) -> Decimal:
        if promo_code is None:
            return Decimal("0")
        if good.exclude_from_promo_actions:
            return Decimal("0")
        if promo_code.category_id is not None and good.category_id != promo_code.category_id:
            return Decimal("0")
        return promo_code.discount
