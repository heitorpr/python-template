from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from domain.repositories import HeroRepository, TeamRepository
from domain.services import HeroService, TeamService
from web.deps.db import get_db_session
from web.deps.repositories import get_hero_repository, get_team_repository


def get_hero_service(
    hero_repository: HeroRepository = Depends(get_hero_repository),
    team_repository: TeamRepository = Depends(get_team_repository),
    unit_of_work: AsyncSession = Depends(get_db_session),
) -> HeroService:
    return HeroService(
        hero_repository=hero_repository,
        team_repository=team_repository,
        unit_of_work=unit_of_work,
    )


def get_team_service(
    team_repository: TeamRepository = Depends(get_team_repository),
    hero_repository: HeroRepository = Depends(get_hero_repository),
    unit_of_work: AsyncSession = Depends(get_db_session),
) -> TeamService:
    return TeamService(
        team_repository=team_repository,
        hero_repository=hero_repository,
        unit_of_work=unit_of_work,
    )
