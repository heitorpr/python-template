from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.db import AsyncSessionLocal

"""Dependency for getting a database session.

The session never commits by itself: a use case commits its changes through
its unit of work, and this dependency only rolls the changes back when the
use case fails.
"""


async def get_db_session() -> AsyncGenerator[AsyncSession]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
