"""Send errors to Sentry, tagged with the OpenTelemetry trace id.

Sentry never creates its own traces (``traces_sample_rate=0``); the tag is
what links each Sentry event to the OTel span in Tempo.
"""

import logging

import sentry_sdk
from opentelemetry import trace
from sentry_sdk.client import NonRecordingClient
from sentry_sdk.types import Event, Hint

from core.settings import settings

logger = logging.getLogger(__name__)


def _add_trace_id(event: Event, hint: Hint) -> Event | None:
    context = trace.get_current_span().get_span_context()
    if context.is_valid:
        event["tags"] = {**event.get("tags", {}), "trace_id": format(context.trace_id, "032x")}
    return event


def setup_sentry(dsn: str | None = None) -> bool:
    """Initialize Sentry when a DSN is configured. Returns True when enabled."""
    dsn = dsn or settings.sentry_dsn
    if not dsn:
        logger.info("Sentry DSN is empty; Sentry is disabled.")
        return False

    # Sentry records errors only; OpenTelemetry owns the traces.
    sentry_sdk.init(dsn=dsn, traces_sample_rate=0.0)
    sentry_sdk.get_global_scope().add_event_processor(_add_trace_id)
    logger.info("Sentry enabled.")
    return True


def is_enabled() -> bool:
    client = sentry_sdk.get_global_scope().client
    return client is not None and not isinstance(client, NonRecordingClient)
