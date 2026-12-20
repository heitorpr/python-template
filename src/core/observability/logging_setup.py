"""Emit structured JSON logs on stdout; the OTel collector ships them to Loki.

``LoggingInstrumentor`` installs a record factory that stamps every log record
created inside a span with ``otelTraceID``/``otelSpanID``; the JSON formatter
then passes those through to Loki as the correlation keys.
"""

import logging
import sys
from typing import IO

from opentelemetry.instrumentation.logging import LoggingInstrumentor
from pythonjsonlogger.json import JsonFormatter

from src.core.settings import settings

_configured = False


def make_formatter() -> JsonFormatter:
    """One JSON line per record: level, message, time, service, plus record extras."""
    return JsonFormatter(
        fmt=["levelname", "message"],
        timestamp="time",
        rename_fields={"levelname": "level"},
        static_fields={"service": settings.name},
    )


def _has_json_handler(logger: logging.Logger) -> bool:
    return any(
        isinstance(handler, logging.StreamHandler) and isinstance(handler.formatter, JsonFormatter)
        for handler in logger.handlers
    )


def setup_logging(stream: IO[str] = sys.stdout) -> None:
    """Point the root logger at a JSON handler. Idempotent."""
    global _configured
    if _configured:
        return
    _configured = True

    root = logging.getLogger()
    root.setLevel(logging.INFO)
    if not _has_json_handler(root):
        handler = logging.StreamHandler(stream)
        handler.setFormatter(make_formatter())
        root.addHandler(handler)

    # Inject the active span's ids into each record without basicConfig or an
    # OTLP handler of our own: the collector already owns log export.
    # Under the opentelemetry-instrument CLI this call may be a no-op (the
    # distro instruments logging first); correlation then comes from
    # OTEL_PYTHON_LOG_CORRELATION=true, which has the same effect.
    LoggingInstrumentor().instrument(
        inject_trace_context=True,
        enable_log_auto_instrumentation=False,
    )
