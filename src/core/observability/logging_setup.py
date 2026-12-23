"""Emit structured JSON logs on stdout; the OTel collector ships them to Loki.

``LoggingInstrumentor`` stamps every log record created inside a span with
``otelTraceID``/``otelSpanID``; the JSON formatter renames those to
``trace_id``/``span_id`` so Loki can correlate them with the Tempo traces.
"""

import logging
import sys
from typing import IO

from opentelemetry.instrumentation.logging import LoggingInstrumentor
from pythonjsonlogger.json import JsonFormatter

from core.settings import settings

# Membership (not a bool reassignment) marks that setup ran, so the guard
# needs no `global` statement; tests reset it with .clear().
_configured = set()


def make_formatter() -> JsonFormatter:
    """One JSON line per record: level, message, timestamp, service, trace_id, span_id.

    ``trace_id``/``span_id`` default to empty strings so every line carries a stable
    schema for Loki; records created inside a span override them via the renamed
    ``otelTraceID``/``otelSpanID`` extras.
    """
    return JsonFormatter(
        fmt=["levelname", "message"],
        timestamp="timestamp",
        rename_fields={
            "levelname": "level",
            "otelTraceID": "trace_id",
            "otelSpanID": "span_id",
        },
        static_fields={"service": settings.name, "trace_id": "", "span_id": ""},
    )


def _has_json_handler(logger: logging.Logger) -> bool:
    return any(
        isinstance(handler, logging.StreamHandler) and isinstance(handler.formatter, JsonFormatter)
        for handler in logger.handlers
    )


def setup_logging(stream: IO[str] = sys.stdout) -> None:
    """Point the root logger at a JSON handler. Idempotent."""
    if _configured:
        return
    _configured.add(0)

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
