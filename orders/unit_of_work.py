from types import TracebackType

from django.db import transaction

from orders.domain.ports.unit_of_work import UnitOfWork


class DjangoUnitOfWork(UnitOfWork):
    def __enter__(self) -> UnitOfWork:
        self._atomic = transaction.atomic()
        self._atomic.__enter__()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> bool | None:
        return self._atomic.__exit__(exc_type, exc_val, exc_tb)
