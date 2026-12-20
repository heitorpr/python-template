from uuid import UUID

from fastapi import APIRouter, status
from sqlalchemy.exc import IntegrityError

from src.core.api.problems import problem_responses
from src.core.deps import HeroServiceDep
from src.domain.exceptions import HeroAlreadyExistsError
from src.domain.models.hero import HeroCreate as DomainHeroCreate
from src.domain.models.hero import HeroUpdate as DomainHeroUpdate
from src.schemas.hero import HeroCreate, HeroPublic, HeroUpdate

router = APIRouter()


@router.post(
    "/",
    summary="Create a hero",
    description="Create a hero with all the information",
    tags=["heroes"],
    response_model=HeroPublic,
    status_code=status.HTTP_201_CREATED,
    responses=problem_responses(
        status.HTTP_404_NOT_FOUND,
        status.HTTP_409_CONFLICT,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ),
)
async def create_hero(hero_create: HeroCreate, service: HeroServiceDep):
    try:
        hero = await service.create_hero(
            DomainHeroCreate(**hero_create.model_dump(exclude_unset=True))
        )
        return HeroPublic(**hero.model_dump())
    except IntegrityError as error:
        raise HeroAlreadyExistsError() from error


@router.get(
    "/{uuid}",
    summary="get a hero",
    description="Get a hero using the uuid",
    tags=["heroes"],
    response_model=HeroPublic,
    status_code=status.HTTP_200_OK,
    responses=problem_responses(
        status.HTTP_404_NOT_FOUND,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ),
)
async def get_hero(uuid: UUID, service: HeroServiceDep):
    hero = await service.get_hero(uuid)
    return HeroPublic(**hero.model_dump())


@router.put(
    "/{uuid}",
    summary="Update a hero",
    description="Update a hero using the uuid",
    tags=["heroes"],
    response_model=HeroPublic,
    status_code=status.HTTP_200_OK,
    responses=problem_responses(
        status.HTTP_404_NOT_FOUND,
        status.HTTP_409_CONFLICT,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ),
)
async def update_hero(uuid: UUID, hero_update: HeroUpdate, service: HeroServiceDep):
    try:
        hero = await service.update_hero(
            uuid, DomainHeroUpdate(**hero_update.model_dump(exclude_unset=True))
        )
        return HeroPublic(**hero.model_dump())
    except IntegrityError as error:
        raise HeroAlreadyExistsError() from error


@router.delete(
    "/{uuid}",
    summary="Delete a hero",
    description="Delete a hero using the uuid",
    tags=["heroes"],
    status_code=status.HTTP_204_NO_CONTENT,
    responses=problem_responses(
        status.HTTP_404_NOT_FOUND,
        status.HTTP_422_UNPROCESSABLE_CONTENT,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
    ),
)
async def delete_hero(uuid: UUID, service: HeroServiceDep):
    await service.delete_hero(uuid)
