from uuid import UUID

from src.domain.models import Hero
from src.domain.models.hero import HeroCreate, HeroUpdate
from src.domain.repositories import HeroRepository, TeamRepository


class HeroService:
    def __init__(self, hero_repository: HeroRepository, team_repository: TeamRepository):
        self.hero_repository = hero_repository
        self.team_repository = team_repository

    async def create_hero(self, hero_create: HeroCreate) -> Hero:
        team = None
        if hero_create.team_uuid:
            team = await self.team_repository.get(hero_create.team_uuid)

        return await self.hero_repository.create(hero_create, team)

    async def get_hero(self, uuid: UUID) -> Hero:
        return await self.hero_repository.get(uuid)

    async def update_hero(self, uuid: UUID, hero_update: HeroUpdate) -> Hero:
        hero = await self.hero_repository.get(uuid)

        team = None
        if hero_update.team_uuid:
            team = await self.team_repository.get(hero_update.team_uuid)

        return await self.hero_repository.update(hero, hero_update, team)

    async def delete_hero(self, uuid: UUID) -> None:
        hero = await self.hero_repository.get(uuid)
        await self.hero_repository.delete(hero)
