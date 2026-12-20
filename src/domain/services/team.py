from uuid import UUID

from src.domain.models import Hero, Team
from src.domain.models.team import TeamCreate, TeamUpdate
from src.domain.ports.unit_of_work import UnitOfWork
from src.domain.repositories.hero import HeroRepository
from src.domain.repositories.team import TeamRepository


class TeamService:
    def __init__(
        self,
        team_repository: TeamRepository,
        hero_repository: HeroRepository,
        unit_of_work: UnitOfWork | None = None,
    ):
        self.team_repository = team_repository
        self.hero_repository = hero_repository
        self.unit_of_work = unit_of_work

    async def _commit(self) -> None:
        """Commit the use case's changes exactly once, when a unit of work was provided."""
        if self.unit_of_work is not None:
            await self.unit_of_work.commit()

    async def create_team(self, team_create: TeamCreate) -> Team:
        team = await self.team_repository.create(team_create)
        await self._commit()

        return team

    async def get_team(self, uuid: UUID) -> Team:
        return await self.team_repository.get(uuid)

    async def update_team(self, uuid: UUID, team_update: TeamUpdate) -> Team:
        team = await self.team_repository.get(uuid)

        updated_team = await self.team_repository.update(team, team_update)
        await self._commit()

        return updated_team

    async def delete_team(self, uuid: UUID) -> None:
        team = await self.team_repository.get(uuid)
        await self.team_repository.delete(team)
        await self._commit()

    async def get_heroes(self, uuid: UUID) -> list[Hero]:
        team = await self.team_repository.get(uuid)
        return await self.hero_repository.get_by_team(team.id)
