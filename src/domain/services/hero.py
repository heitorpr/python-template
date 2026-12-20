from uuid import UUID

from src.domain.models import Hero
from src.domain.models.hero import HeroCreate, HeroUpdate
from src.domain.ports.unit_of_work import UnitOfWork
from src.domain.repositories import HeroRepository, TeamRepository


class HeroService:
    def __init__(
        self,
        hero_repository: HeroRepository,
        team_repository: TeamRepository,
        unit_of_work: UnitOfWork | None = None,
    ):
        self.hero_repository = hero_repository
        self.team_repository = team_repository
        self.unit_of_work = unit_of_work

    async def _commit(self) -> None:
        """Commit the use case's changes exactly once, when a unit of work was provided."""
        if self.unit_of_work is not None:
            await self.unit_of_work.commit()

    async def create_hero(self, hero_create: HeroCreate) -> Hero:
        team = None
        if hero_create.team_uuid:
            team = await self.team_repository.get(hero_create.team_uuid)

        hero = await self.hero_repository.create(hero_create, team)
        await self._commit()

        return hero

    async def get_hero(self, uuid: UUID) -> Hero:
        return await self.hero_repository.get(uuid)

    async def update_hero(self, uuid: UUID, hero_update: HeroUpdate) -> Hero:
        hero = await self.hero_repository.get(uuid)

        team = None
        if hero_update.team_uuid:
            team = await self.team_repository.get(hero_update.team_uuid)

        updated_hero = await self.hero_repository.update(hero, hero_update, team)
        await self._commit()

        return updated_hero

    async def delete_hero(self, uuid: UUID) -> None:
        hero = await self.hero_repository.get(uuid)
        await self.hero_repository.delete(hero)
        await self._commit()
