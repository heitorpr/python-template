from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware import Middleware
from prometheus_fastapi_instrumentator import Instrumentator
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.base import BaseHTTPMiddleware

from src.core.api import api_router
from src.core.api.problems import (
    handle_conflict,
    handle_http_error,
    handle_not_found,
    handle_unexpected,
    handle_validation,
)
from src.core.api.routes.app import health_check
from src.core.api.routes.health import router as health_router
from src.core.api.signing import signing
from src.core.db import async_engine
from src.core.middleware.security import SecurityHeadersMiddleware
from src.core.observability.logging_setup import setup_logging
from src.core.observability.sentry_setup import setup_sentry
from src.core.observability.tracing import instrument_app
from src.core.settings import settings
from src.domain.exceptions import DomainError
from src.domain.repositories.exceptions import NoHeroFound, NoTeamFound

# Observability must be configured before the app emits any log line.
setup_logging()
setup_sentry()

EXCLUDED_PATHS = {
    "/docs",
    "/redoc",
    "/openapi.json",
    "/metrics",
    "/health",
    "/health/live",
    "/health/ready",
}


class SignatureMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path in EXCLUDED_PATHS:
            return await call_next(request)

        try:
            await signing(request)
        except StarletteHTTPException as error:
            return await handle_http_error(request, error)
        return await call_next(request)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    # Cleanup idle connections
    await async_engine.dispose()


app = FastAPI(
    lifespan=lifespan,
    middleware=[Middleware(SecurityHeadersMiddleware), Middleware(SignatureMiddleware)],
)

app.include_router(api_router, prefix="/api")
app.include_router(health_router, prefix="/health")
# Domain errors are mapped to HTTP once, at the transport boundary.
app.add_exception_handler(NoHeroFound, handle_not_found)
app.add_exception_handler(NoTeamFound, handle_not_found)
app.add_exception_handler(DomainError, handle_conflict)
app.add_exception_handler(RequestValidationError, handle_validation)
app.add_exception_handler(StarletteHTTPException, handle_http_error)
app.add_exception_handler(Exception, handle_unexpected)
# Unauthenticated liveness probe for external healthcheckers (same check as /api/healthz)
app.add_api_route("/health", health_check, methods=["GET"])

prometheus_inst = Instrumentator(
    should_group_status_codes=False,
    excluded_handlers=["/metrics", "/health", "/health/live", "/health/ready"],
)

prometheus_inst.instrument(app, metric_namespace=settings.namespace, metric_subsystem=settings.name)
# /metrics must exist without running the lifespan (healthcheckers probe before readiness).
prometheus_inst.expose(app)

# One server span per request; probes and docs are excluded (see observability/tracing).
instrument_app(app)
