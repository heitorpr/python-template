"""Map failures to RFC 7807 Problem Details at the HTTP boundary.

Domain code never sees HTTP: exceptions raised inside routers are translated
exactly once, here, into ``application/problem+json`` responses.
"""

import logging
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from opentelemetry import trace
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.web.schemas.problem import Problem, ProblemError

logger = logging.getLogger(__name__)

PROBLEM_MEDIA_TYPE = "application/problem+json"

_TITLES: dict[int, str] = {
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not found",
    405: "Method not allowed",
    409: "Conflict",
    422: "Validation failed",
    429: "Too many requests",
    500: "Internal server error",
    503: "Service unavailable",
}

_PROBLEM_DESCRIPTIONS: dict[int, str] = {
    404: "The requested resource was not found.",
    409: "The request conflicts with the current state of the resource.",
    422: "The request is invalid.",
    500: "An unexpected error occurred.",
    503: "A required dependency is unavailable.",
}


def title_for(status_code: int) -> str:
    """The RFC 7807 title for a status code."""
    return _TITLES.get(status_code, "Error")


def problem_responses(*status_codes: int) -> dict[int | str, dict[str, Any]]:
    """OpenAPI descriptions of the Problem Details responses for the given status codes."""
    responses: dict[int | str, dict[str, Any]] = {}
    for code in status_codes:
        responses[code] = {"model": Problem, "description": _PROBLEM_DESCRIPTIONS[code]}
    return responses


def _field_name(loc: list[str | int]) -> str:
    """The field name from a validation error location, without the top-level part."""
    parts = [str(part) for part in loc if isinstance(part, str)]
    if parts and parts[0] in {"body", "path", "query", "header", "cookie"}:
        parts = parts[1:]
    return ".".join(parts)


def current_trace_id() -> str:
    """The OpenTelemetry trace id of the active span, 32 lowercase hex chars."""
    context = trace.get_current_span().get_span_context()
    return format(context.trace_id, "032x")


def problem(
    status_code: int,
    title: str,
    detail: str,
    request: Request | None = None,
    errors: list[ProblemError] | None = None,
) -> JSONResponse:
    content: dict = {
        "type": "about:blank",
        "title": title,
        "status": status_code,
        "detail": detail,
        "instance": request.url.path if request is not None else "",
        "trace_id": current_trace_id(),
    }
    if errors is not None:
        content["errors"] = [error.model_dump() for error in errors]
    return JSONResponse(status_code=status_code, content=content, media_type=PROBLEM_MEDIA_TYPE)


async def handle_not_found(request: Request, exc: Exception) -> JSONResponse:
    """Registered for NoHeroFound / NoTeamFound."""
    return problem(404, title_for(404), str(exc), request)


async def handle_conflict(request: Request, exc: Exception) -> JSONResponse:
    """Registered for DomainError subclasses."""
    return problem(409, title_for(409), str(exc), request)


async def handle_validation(request: Request, exc: Exception) -> JSONResponse:
    """Registered for RequestValidationError."""
    if not isinstance(exc, RequestValidationError):
        return problem(500, title_for(500), "An unexpected error occurred.", request)
    errors = [
        ProblemError(field=_field_name(error["loc"]), message=str(error["msg"]))
        for error in exc.errors()
    ]
    return problem(422, title_for(422), "One or more fields are invalid.", request, errors)


async def handle_http_error(request: Request, exc: Exception) -> JSONResponse:
    """Registered for HTTPException; also used by the signing middleware."""
    if not isinstance(exc, StarletteHTTPException):
        return problem(500, title_for(500), "An unexpected error occurred.", request)
    detail = str(exc.detail) if exc.detail is not None else title_for(exc.status_code)
    return problem(exc.status_code, title_for(exc.status_code), detail, request)


async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
    """5xx responses never carry the internal message; it is logged instead."""
    logger.exception("Unhandled exception: %s", exc)
    return problem(500, title_for(500), "An unexpected error occurred.", request)
