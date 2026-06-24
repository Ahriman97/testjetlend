from orders.domain.entities.good import Good
from orders.domain.entities.order import Order
from orders.domain.entities.promo_code import PromoCode
from orders.domain.entities.promo_code_usage import PromoCodeUsage
from orders.domain.entities.user import User
from orders.domain.ports.repositories import (
    GoodRepository,
    OrderRepository,
    PromoCodeRepository,
    PromoCodeUsageRepository,
    UserRepository,
)
from orders.exceptions import GoodNotFound, PromoCodeNotFound, UserNotFound


def _matches_attributes(entity: object, attributes: dict[str, object]) -> bool:
    for name, value in attributes.items():
        if name.endswith("__in"):
            if getattr(entity, name[:-4]) not in value:
                return False
        elif getattr(entity, name) != value:
            return False
    return True


def _next_id(storage: dict[int, object]) -> int:
    return max(storage, default=0) + 1


def _ordered_by_id[T](storage: dict[int, T]) -> list[T]:
    return [storage[entity_id] for entity_id in sorted(storage)]


class FakeUserRepository(UserRepository):
    def __init__(self, users: dict[int, User] | None = None) -> None:
        self._users = dict(users or {})

    @property
    def users(self) -> list[User]:
        return _ordered_by_id(self._users)

    def get_by(self, **attributes: object) -> User:
        for user in self._users.values():
            if _matches_attributes(user, attributes):
                return user
        user_id = attributes.get("id")
        raise UserNotFound(int(user_id))  # type: ignore[arg-type]


class FakeGoodRepository(GoodRepository):
    def __init__(self, goods: dict[int, Good] | None = None) -> None:
        self._goods = dict(goods or {})

    @property
    def goods(self) -> list[Good]:
        return _ordered_by_id(self._goods)

    def find_by(self, **attributes: object) -> list[Good]:
        if "id__in" in attributes:
            good_ids = attributes["id__in"]
            return [self._goods[good_id] for good_id in good_ids if good_id in self._goods]
        return [good for good in self._goods.values() if _matches_attributes(good, attributes)]

    def get_by(self, **attributes: object) -> Good:
        for good in self._goods.values():
            if _matches_attributes(good, attributes):
                return good
        good_id = attributes.get("id")
        raise GoodNotFound([int(good_id)])  # type: ignore[arg-type]


class FakePromoCodeRepository(PromoCodeRepository):
    def __init__(self, promo_codes: dict[int, PromoCode] | None = None) -> None:
        self._promo_codes = dict(promo_codes or {})

    @property
    def promo_codes(self) -> list[PromoCode]:
        return _ordered_by_id(self._promo_codes)

    def get_by(self, **attributes: object) -> PromoCode:
        for promo_code in self._promo_codes.values():
            if _matches_attributes(promo_code, attributes):
                return promo_code
        raise PromoCodeNotFound(str(attributes.get("code")))


class FakePromoCodeUsageRepository(PromoCodeUsageRepository):
    def __init__(self, usages: dict[int, PromoCodeUsage] | None = None) -> None:
        self._usages = dict(usages or {})

    @property
    def usages(self) -> list[PromoCodeUsage]:
        return _ordered_by_id(self._usages)

    def find_by(self, **attributes: object) -> list[PromoCodeUsage]:
        return [usage for usage in self._usages.values() if _matches_attributes(usage, attributes)]

    def save(self, usage: PromoCodeUsage) -> PromoCodeUsage:
        usage.id = _next_id(self._usages)
        self._usages[usage.id] = usage
        return usage


class FakeOrderRepository(OrderRepository):
    def __init__(self, orders: dict[int, Order] | None = None) -> None:
        self._orders = dict(orders or {})

    @property
    def orders(self) -> list[Order]:
        return _ordered_by_id(self._orders)

    def save(self, order: Order) -> Order:
        order.id = _next_id(self._orders)
        self._orders[order.id] = order
        return order
