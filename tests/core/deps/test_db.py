from urllib.parse import urlparse

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio.engine import AsyncEngine

from src.core.deps.db import get_db_session
from src.core.deps.services import get_hero_service, get_team_service
from src.domain.repositories import HeroRepository, TeamRepository


async def test_get_db_session(db_url: str):
    async for session in get_db_session():
        assert isinstance(session, AsyncSession)

        bind = session.bind
        assert isinstance(bind, AsyncEngine)

        session_url = str(bind.url)

        parsed_session_url = urlparse(session_url)
        parsed_expected_url = urlparse(db_url)

        assert parsed_session_url.scheme == parsed_expected_url.scheme
        assert parsed_session_url.username == parsed_expected_url.username
        assert parsed_session_url.hostname == parsed_expected_url.hostname
        # Password is hidden, thus not compared
        assert parsed_session_url.port == parsed_expected_url.port
        assert parsed_session_url.path == parsed_expected_url.path


async def test_get_db_session_rolls_back_when_the_use_case_fails(mocker):
    mock_session = mocker.AsyncMock()
    mocker.patch("src.core.deps.db.AsyncSessionLocal", return_value=mock_session)

    mock_session.__aenter__.return_value = mock_session
    mock_session.__aexit__.return_value = None

    gen = get_db_session()
    await anext(gen)

    # Simulate a use case that failed while holding the session: the framework
    # throws the error back into the suspended generator.
    with pytest.raises(ValueError, match="Erro simulado"):
        await gen.athrow(ValueError("Erro simulado"))

    mock_session.rollback.assert_awaited_once()
    mock_session.commit.assert_not_awaited()


def test_get_hero_service_receives_the_session_as_unit_of_work(db_session):
    service = get_hero_service(
        hero_repository=HeroRepository(db_session),
        team_repository=TeamRepository(db_session),
        unit_of_work=db_session,
    )

    assert service.unit_of_work is db_session


def test_get_team_service_receives_the_session_as_unit_of_work(db_session):
    service = get_team_service(
        team_repository=TeamRepository(db_session),
        hero_repository=HeroRepository(db_session),
        unit_of_work=db_session,
    )

    assert service.unit_of_work is db_session
