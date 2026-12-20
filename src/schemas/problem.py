from pydantic import BaseModel, Field


class ProblemError(BaseModel):
    field: str
    message: str


class Problem(BaseModel):
    """RFC 7807 Problem Details response body."""

    type: str = "about:blank"
    title: str
    status: int
    detail: str
    instance: str
    trace_id: str = Field(pattern=r"^[0-9a-f]{32}$")
    errors: list[ProblemError] | None = None
