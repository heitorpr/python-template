"""HTTP request and response schemas for teams.

These are the wire contract of the API. They know nothing about persistence
or domain rules; routers convert between them and domain models.
"""

from uuid import UUID

from pydantic import BaseModel, Field

__all__ = ["TeamCreate", "TeamPublic", "TeamUpdate"]


class TeamCreate(BaseModel):
    name: str = Field(title="Team name")
    headquarters: str = Field(title="Team headquarters")


class TeamUpdate(BaseModel):
    name: str | None = Field(default=None, title="Team name")
    headquarters: str | None = Field(default=None, title="Team headquarters")


class TeamPublic(BaseModel):
    name: str = Field(title="Team name")
    headquarters: str = Field(title="Team headquarters")
    uuid: UUID
