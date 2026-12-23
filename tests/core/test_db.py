import pytest

from core.db import check_database


@pytest.mark.asyncio(loop_scope="session")
async def test_check_database_executes_when_the_database_answers(db_engine, mocker):
    mocker.patch("core.db.async_engine", db_engine)

    await check_database()


@pytest.mark.asyncio(loop_scope="session")
async def test_check_database_propagates_when_it_cannot_connect(mocker):
    class BrokenEngine:
        def connect(self):
            raise RuntimeError("database unreachable")

    mocker.patch("core.db.async_engine", BrokenEngine())

    with pytest.raises(RuntimeError, match="database unreachable"):
        await check_database()
