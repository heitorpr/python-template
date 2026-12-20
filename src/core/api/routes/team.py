from uuid import UUID

from fastapi import APIRouter, status
from sqlalchemy.exc import IntegrityError

from src.core.api.problems import problem_responses
from src.core.deps import TeamServiceDep
from src.domain.exceptions import TeamAlreadyExistsError
from src.domain.models.team import TeamCreate as DomainTeamCreate
from src.domain.models.team import TeamUpdate as DomainTeamUpdate
from src.schemas.hero import HeroPublic
from src.schemas.team import TeamCreate, TeamPublic, TeamUpdate

router = APIRouter()


@router.post(
    "/",
    summary="Create a team",
    description="Create a team with all the information",
    tags=["teams"],
    response_model=TeamPublic,
    status_code=status.HTTP_201_CREATED,
    responses=problem_responses(
        status.HTTP_409_CONFLICT,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ),
)
async def create_team(team_create: TeamCreate, service: TeamServiceDep):
    try:
        team = await service.create_team(
            DomainTeamCreate(**team_create.model_dump(exclude_unset=True))
        )
        return TeamPublic(**team.model_dump())
    except IntegrityError as error:
        raise TeamAlreadyExistsError() from error


@router.get(
    "/{uuid}",
    summary="get a team",
    description="Get a team using the uuid",
    tags=["teams"],
    response_model=TeamPublic,
    status_code=status.HTTP_200_OK,
    responses=problem_responses(
        status.HTTP_404_NOT_FOUND,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ),
)
async def get_team(uuid: UUID, service: TeamServiceDep):
    team = await service.get_team(uuid)
    return TeamPublic(**team.model_dump())


@router.put(
    "/{uuid}",
    summary="Update a team",
    description="Update a team using the uuid",
    tags=["teams"],
    response_model=TeamPublic,
    status_code=status.HTTP_200_OK,
    responses=problem_responses(
        status.HTTP_404_NOT_FOUND,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ),
)
async def update_team(uuid: UUID, team_update: TeamUpdate, service: TeamServiceDep):
    team = await service.update_team(
        uuid, DomainTeamUpdate(**team_update.model_dump(exclude_unset=True))
    )
    return TeamPublic(**team.model_dump())


@router.delete(
    "/{uuid}",
    summary="Delete a team",
    description="Delete a team using the uuid",
    tags=["teams"],
    status_code=status.HTTP_204_NO_CONTENT,
    responses=problem_responses(
        status.HTTP_404_NOT_FOUND,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ),
)
async def delete_team(uuid: UUID, service: TeamServiceDep):
    return await service.delete_team(uuid)


@router.get(
    "/{uuid}/heroes",
    summary="Get heroes from a team",
    description="Get heroes from a team using the uuid",
    tags=["teams"],
    response_model=list[HeroPublic],
    status_code=status.HTTP_200_OK,
    responses=problem_responses(
        status.HTTP_404_NOT_FOUND,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ),
)
async def get_team_heroes(uuid: UUID, service: TeamServiceDep):
    heroes = await service.get_heroes(uuid)
    return [HeroPublic(**hero.model_dump()) for hero in heroes]
