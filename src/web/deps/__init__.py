"""Compatibility shim; the canonical module is src.core.deps."""

from src.core.deps import HeroServiceDep, SessionDep, TeamServiceDep
from src.core.deps.db import get_db_session

__all__ = ["HeroServiceDep", "SessionDep", "TeamServiceDep", "get_db_session"]
