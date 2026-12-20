"""JSON logging, tracing and Sentry wiring follow the observability rules."""

import json
import logging

from opentelemetry import trace as otel_trace
from pythonjsonlogger.json import JsonFormatter

from src.core.observability import logging_setup, sentry_setup, tracing


def test_json_formatter_emits_contract_fields():
    record = logging.LogRecord("python-template", logging.INFO, __file__, 1, "hello", None, None)
    payload = json.loads(logging_setup.make_formatter().format(record))

    assert payload["level"] == "INFO"
    assert payload["message"] == "hello"
    assert payload["service"] == "python_template"
    assert "timestamp" in payload
    # Outside a span the correlation fields are present but empty.
    assert payload["trace_id"] == ""
    assert payload["span_id"] == ""


def test_json_formatter_renames_otel_ids_to_trace_fields():
    record = logging.LogRecord("python-template", logging.INFO, __file__, 1, "hi", None, None)
    record.otelTraceID = "a" * 32
    record.otelSpanID = "b" * 16

    payload = json.loads(logging_setup.make_formatter().format(record))

    assert payload["trace_id"] == "a" * 32
    assert payload["span_id"] == "b" * 16
    assert "otelTraceID" not in payload
    assert "otelSpanID" not in payload


def test_setup_logging_is_idempotent():
    logging_setup._configured = False
    root = logging.getLogger()

    logging_setup.setup_logging()
    logging_setup.setup_logging()

    json_handlers = [
        h
        for h in root.handlers
        if isinstance(h, logging.StreamHandler) and isinstance(h.formatter, JsonFormatter)
    ]
    assert len(json_handlers) == 1


def test_setup_sentry_disabled_without_dsn(mocker):
    init = mocker.patch("sentry_sdk.init")
    mocker.patch("src.core.observability.sentry_setup.settings.sentry_dsn", "")

    assert sentry_setup.setup_sentry() is False
    assert not sentry_setup.is_enabled()
    init.assert_not_called()


def test_setup_sentry_enabled_with_dsn(mocker):
    init = mocker.patch("sentry_sdk.init")
    get_global_scope = mocker.patch("sentry_sdk.get_global_scope")

    enabled = sentry_setup.setup_sentry(dsn="https://key@example.ingest.sentry.io/1")

    assert enabled is True
    init.assert_called_once()
    assert init.call_args.kwargs["dsn"] == "https://key@example.ingest.sentry.io/1"
    assert init.call_args.kwargs["traces_sample_rate"] == 0.0
    assert get_global_scope.return_value.add_event_processor.called


def test_event_processor_tags_active_span(mocker):
    context = otel_trace.SpanContext(trace_id=0x0123, span_id=0xAB, is_remote=True)
    span = mocker.MagicMock()
    span.get_span_context.return_value = context
    mocker.patch.object(sentry_setup.trace, "get_current_span", return_value=span)

    event = sentry_setup._add_trace_id({}, {})

    assert event is not None
    assert event.get("tags") == {"trace_id": "00000000000000000000000000000123"}


def test_event_processor_keeps_existing_tags(mocker):
    context = otel_trace.SpanContext(trace_id=0x0123, span_id=0xAB, is_remote=True)
    span = mocker.MagicMock()
    span.get_span_context.return_value = context
    mocker.patch.object(sentry_setup.trace, "get_current_span", return_value=span)

    event = sentry_setup._add_trace_id({"tags": {"env": "test"}}, {})

    assert event is not None
    assert event.get("tags") == {"env": "test", "trace_id": "00000000000000000000000000000123"}


def test_event_processor_without_span_leaves_event_untouched():
    event = sentry_setup._add_trace_id({}, {})

    assert event is not None
    assert "tags" not in event


def test_instrument_app_adds_otel_middleware():
    from fastapi import FastAPI

    app = FastAPI()
    tracing.instrument_app(app)

    assert hasattr(app, "_original_build_middleware_stack")
