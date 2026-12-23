"""Liveness and readiness probes for the orchestration layer.

``/health/live`` proves the process can serve requests; ``/health/ready``
proves the server can do its work, checking only its own required
dependencies (the database) with a short timeout.
"""

import asyncio

from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy import text

from core.db import async_engine
from web.api.problems import problem, problem_responses, title_for

router = APIRouter()

READY_TIMEOUT_SECONDS = 3


async def _check_database() -> None:
    async with async_engine.connect() as connection:
        await connection.execute(text("SELECT 1"))


@router.get("/live")
async def liveness() -> dict[str, str]:
    """Confirm the process can serve requests; no external checks."""
    return {"status": "ok"}


@router.get(
    "/ready",
    responses=problem_responses(status.HTTP_503_SERVICE_UNAVAILABLE),
)
async def readiness(request: Request) -> JSONResponse:
    """Confirm the server can do its work: its own database answers."""
    try:
        await asyncio.wait_for(_check_database(), timeout=READY_TIMEOUT_SECONDS)
    except Exception:  # noqa: BLE001 — readiness maps every failure to 503; a narrower catch would leak some as 500s
        return problem(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            title_for(status.HTTP_503_SERVICE_UNAVAILABLE),
            "Dependency unavailable: database",
            request,
        )
    return JSONResponse(status_code=status.HTTP_200_OK, content={"status": "ok"})
