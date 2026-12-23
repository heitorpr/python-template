"""Request tracing instruments the FastAPI app at the web boundary."""

from src.web.observability import tracing


def test_instrument_app_adds_otel_middleware():
    from fastapi import FastAPI

    app = FastAPI()
    tracing.instrument_app(app)

    assert hasattr(app, "_original_build_middleware_stack")
