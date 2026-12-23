# Python Template

FastAPI + SQLModel + PostgreSQL project template, with tests, migrations, observability and a Makefile for everyday development.

## Prerequisites

- [uv](https://docs.astral.sh/uv/)
- Docker + Docker Compose
- [k6](https://k6.io/docs/) (only for load testing)

```shell
# install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

## Setup

```shell
cp .env.example .env   # fill in the real values; never commit .env
make setup             # create the venv and install dependencies
make start             # build + start the stack (app + database)
make migrate           # apply pending database migrations
```

## Commands

All day-to-day tasks are driven by the `Makefile`. Run `make help` (or just `make`) to list them.

| Command         | What it does                                                                        |
| --------------- | ----------------------------------------------------------------------------------- |
| `make setup`    | Creates the virtual environment and installs all dependencies (Python version comes from `.python-version`) |
| `make lint`     | Runs all quality checks: `ruff format --check`, `ruff check`, `pyright`, the import-linter architecture contracts, and the API contract check |
| `make lint-fix` | Auto-fixes lint issues with `ruff check --fix` and formats the code with `ruff format` |
| `make test`     | Runs the test suite. Coverage is measured and the run **fails if coverage drops below 90%** |
| `make audit`    | Scans the dependency lockfile for known vulnerabilities (OSV database)              |
| `make contract` | Regenerates `contracts/openapi.json` from the app schema                            |
| `make contract-check` | Fails if `contracts/openapi.json` is out of date                          |
| `make migrate`  | Applies pending database migrations inside the app container                        |
| `make start`    | Ensures the shared observability network exists, then builds and starts the stack   |
| `make stop`     | Stops and removes the stack                                                         |
| `make status`   | Shows the status of the running services                                            |
| `make logs`     | Follows the logs of all services (last 100 lines)                                   |
| `make shell`    | Opens a shell inside the running app container                                      |

## API contract

The OpenAPI schema is exported to `contracts/openapi.json` (`make contract`). `make lint` fails when the committed contract is out of date, and CI additionally runs `oasdiff break` against the base branch on pull requests so breaking API changes are caught early.

## Observability

The local observability stack lives in `~/projects/local-observability` (Grafana on `http://localhost:4000`) and owns the OpenTelemetry collector, Prometheus, Tempo, and Loki. This repository does **not** run its own Prometheus or Grafana; the app attaches to the shared `shared-observability-network` and exports:

- **Traces** — OpenTelemetry (OTLP/gRPC to `observability-collector:4317`), one server span per request.
- **Logs** — one JSON line per log record (`level`, `message`, `time`, `service`), with `otelTraceID`/`otelSpanID` injected, exported to Loki via the collector.
- **Metrics** — Prometheus `/metrics` endpoint scraped by the shared Prometheus.
- **Errors** — Sentry (set `APP_SENTRY_DSN`; empty disables it), every event tagged with the active span's `trace_id`. Sentry records errors only; OpenTelemetry owns the traces.

All signals meet at the same `trace_id`, and every error response (`application/problem+json`) carries it in the body.

## Load testing

```shell
k6 run --env APP_SECRET_KEY=... tools/k6/heroes.js
```

The script drives the full hero lifecycle (create, get, update, delete) with the same HMAC-SHA256 request signing the API requires.

## Testing

The suite runs against real Postgres instances provided by [testcontainers](https://testcontainers.com/), so Docker must be running. Coverage of `src/` is reported on every run and the test execution fails when it falls below **90%** (`--cov-fail-under=90` in `pyproject.toml`).

## Pre-commit hooks

```shell
uv run pre-commit install -f
uv run pre-commit install --hook-type commit-msg
```

The hooks check formatting, linting, and typing of staged files on every commit.
