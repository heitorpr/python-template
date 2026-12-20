"""HTTP request and response schemas for heroes.

These are the wire contract of the API. They know nothing about persistence
or domain rules; routers convert between them and domain models.
"""

from uuid import UUID

from pydantic import BaseModel, Field

__all__ = ["HeroCreate", "HeroPublic", "HeroUpdate"]


class HeroCreate(BaseModel):
    name: str = Field(title="Hero name")
    secret_name: str = Field(title="Hero secret name")
    age: int | None = Field(default=None, title="Hero age")
    team_uuid: UUID | None = Field(default=None, description="Optional field to link to a team")


class HeroUpdate(BaseModel):
    name: str | None = Field(default=None, title="Hero name")
    secret_name: str | None = Field(default=None, title="Hero secret name")
    age: int | None = Field(default=None, title="Hero age")
    team_uuid: UUID | None = Field(default=None, description="Optional field to link to a team")


class HeroPublic(BaseModel):
    name: str = Field(title="Hero name")
    secret_name: str = Field(title="Hero secret name")
    age: int | None = Field(default=None, title="Hero age")
    uuid: UUID
    team_uuid: UUID | None
