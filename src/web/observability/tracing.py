"""Instrument the FastAPI app for distributed tracing (OTel owns the traces)."""

import logging

from fastapi import FastAPI
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

logger = logging.getLogger(__name__)

# Metrics scrape, liveness/readiness probes and OpenAPI docs would only add
# noise: comma-separated regexes matched against the request path.
_EXCLUDED_URLS = "metrics,health.*,docs,redoc,openapi.json"


def instrument_app(app: FastAPI) -> None:
    """Create one server span per request, except on the excluded paths."""
    FastAPIInstrumentor.instrument_app(app, excluded_urls=_EXCLUDED_URLS)
    logger.info("Tracing enabled; excluded urls: %s", _EXCLUDED_URLS)
