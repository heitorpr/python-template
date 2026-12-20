from typing import Protocol


class UnitOfWork(Protocol):
    """Transactional boundary of a use case.

    A service makes its changes through repositories, which only flush them,
    and commits them exactly once, through this contract, after the use case
    has succeeded. The domain names no engine, driver, or session type.
    """

    async def commit(self) -> None:
        """Make the pending changes of the use case permanent."""
        ...

    async def rollback(self) -> None:
        """Discard the pending changes of the use case."""
        ...
