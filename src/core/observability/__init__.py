"""Observability wiring: JSON logs, distributed tracing, Sentry errors.

OpenTelemetry owns the traces; Sentry only records errors and is tagged with
the active span's ``trace_id`` so every Sentry event meets the API problem
response, the log line, and the Grafana trace at the same id.
"""
