from abc import ABC, abstractmethod

from orders.domain.entities.good import Good
from orders.domain.entities.order import Order
from orders.domain.entities.promo_code import PromoCode
from orders.domain.entities.promo_code_usage import PromoCodeUsage
from orders.domain.entities.user import User


class UserRepository(ABC):
    @abstractmethod
    def get_by(self, **attributes: object) -> User: ...


class GoodRepository(ABC):
    @abstractmethod
    def find_by(self, **attributes: object) -> list[Good]: ...

    @abstractmethod
    def get_by(self, **attributes: object) -> Good: ...


class PromoCodeRepository(ABC):
    @abstractmethod
    def get_by(self, **attributes: object) -> PromoCode: ...


class PromoCodeUsageRepository(ABC):
    @abstractmethod
    def find_by(self, **attributes: object) -> list[PromoCodeUsage]: ...

    @abstractmethod
    def save(self, usage: PromoCodeUsage) -> PromoCodeUsage: ...


class OrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> Order: ...
