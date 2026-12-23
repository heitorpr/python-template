from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from domain.repositories import HeroRepository, TeamRepository
from web.deps.db import get_db_session


def get_hero_repository(db: AsyncSession = Depends(get_db_session)) -> HeroRepository:
    return HeroRepository(db)


def get_team_repository(db: AsyncSession = Depends(get_db_session)) -> TeamRepository:
    return TeamRepository(db)
