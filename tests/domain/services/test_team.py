import pytest

from src.domain.models import Hero, Team
from src.domain.models.hero import HeroUpdate
from src.domain.models.team import TeamUpdate
from src.domain.repositories.exceptions import NoTeamFound
from src.domain.services import TeamService


@pytest.fixture
def team_service(team_repository, hero_repository):
    return TeamService(team_repository=team_repository, hero_repository=hero_repository)


@pytest.mark.asyncio(loop_scope="session")
async def test_create_team(team_service, team_create):
    team = await team_service.create_team(team_create)

    assert isinstance(team, Team)
    assert team.name == team_create.name


@pytest.mark.asyncio(loop_scope="session")
async def test_create_team_commits_through_the_unit_of_work(
    team_repository, hero_repository, team_create, mocker
):
    unit_of_work = mocker.AsyncMock()
    service = TeamService(
        team_repository=team_repository,
        hero_repository=hero_repository,
        unit_of_work=unit_of_work,
    )

    await service.create_team(team_create)

    unit_of_work.commit.assert_awaited_once()


@pytest.mark.asyncio(loop_scope="session")
async def test_get_team(team_service, team):
    found_team = await team_service.get_team(team.uuid)

    assert isinstance(found_team, Team)
    assert found_team.name == team.name


@pytest.mark.asyncio(loop_scope="session")
async def test_update_team(team_service, team):
    update_data = TeamUpdate(name="New Name")
    updated_team = await team_service.update_team(team.uuid, update_data)

    assert isinstance(updated_team, Team)
    assert updated_team.name == update_data.name


@pytest.mark.asyncio(loop_scope="session")
async def test_delete_team(team_service, team):
    await team_service.delete_team(team.uuid)

    with pytest.raises(NoTeamFound):
        await team_service.get_team(team.uuid)


@pytest.mark.asyncio(loop_scope="session")
async def test_get_team_heroes(team_service, hero_repository, team, hero):
    await hero_repository.update(hero, HeroUpdate(team_uuid=team.uuid), team=team)

    heroes = await team_service.get_heroes(team.uuid)

    assert len(heroes) == 1
    assert isinstance(heroes[0], Hero)
    assert heroes[0].name == hero.name
