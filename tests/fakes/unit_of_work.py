from types import TracebackType

from orders.domain.ports.unit_of_work import UnitOfWork


class FakeUnitOfWork(UnitOfWork):
    def __enter__(self) -> UnitOfWork:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> bool | None:
        return None
