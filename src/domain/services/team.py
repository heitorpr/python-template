from uuid import UUID

from src.domain.models import Hero, Team
from src.domain.models.team import TeamCreate, TeamUpdate
from src.domain.repositories.hero import HeroRepository
from src.domain.repositories.team import TeamRepository


class TeamService:
    def __init__(self, team_repository: TeamRepository, hero_repository: HeroRepository):
        self.team_repository = team_repository
        self.hero_repository = hero_repository

    async def create_team(self, team_create: TeamCreate) -> Team:
        return await self.team_repository.create(team_create)

    async def get_team(self, uuid: UUID) -> Team:
        return await self.team_repository.get(uuid)

    async def update_team(self, uuid: UUID, team_update: TeamUpdate) -> Team:
        team = await self.team_repository.get(uuid)
        return await self.team_repository.update(team, team_update)

    async def delete_team(self, uuid: UUID) -> None:
        team = await self.team_repository.get(uuid)
        await self.team_repository.delete(team)

    async def get_heroes(self, uuid: UUID) -> list[Hero]:
        team = await self.team_repository.get(uuid)
        return await self.hero_repository.get_by_team(team.id)
