[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=heitorpr_python-template&metric=alert_status)](https://sonarcloud.io/summary/new_code?id=heitorpr_python-template)

# Python Template

FastAPI + SQLModel + PostgreSQL project template, with tests, migrations, monitoring and a Makefile for everyday development.

## Prerequisites

- [uv](https://docs.astral.sh/uv/)
- Docker + Docker Compose

```shell
# install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

## Commands

All day-to-day tasks are driven by the `Makefile`. Run `make help` (or just `make`) to list them.

| Command          | What it does                                                                        |
| ---------------- | ----------------------------------------------------------------------------------- |
| `make setup`     | Creates the virtual environment and installs all dependencies (Python version comes from `.python-version`) |
| `make lint`      | Runs all quality checks: `ruff check`, `ruff format --check` and `pyright`          |
| `make lint-fix`  | Auto-fixes lint issues with `ruff check --fix` and formats the code with `ruff format` |
| `make start`     | Builds the images and starts the stack (app + database) in the background           |
| `make stop`      | Stops and removes the stack, including the debug-profile services (Prometheus, Grafana, pgAdmin) |
| `make status`    | Shows the status of the running services                                            |
| `make logs`      | Follows the logs of all services (shows the last 100 lines and tails)               |
| `make test`      | Runs the test suite. Coverage is measured and the run **fails if coverage drops below 90%** |
| `make test-coverage` | Runs the test suite and generates an HTML coverage report at `htmlcov/index.html` |
| `make shell`     | Opens a shell inside the running app container                                      |

## Typical workflow

```shell
make setup      # once, per machine
make start      # build + run the app with its database
make test       # run the test suite (coverage >= 90% enforced)
make lint       # verify code quality before committing
make stop       # tear everything down
```

## Additional tasks

### Build the production image locally

```shell
docker build --target=production . -t python_template
```

### Run with the debug tooling

Prometheus (`:9090`), Grafana (`:3001`, admin/admin) and pgAdmin (`:5050`) are available behind compose profiles:

```shell
docker compose --profile 'debug' up -d --build
```

### Migrations

```shell
# run migrations
docker compose exec -it app alembic upgrade head

# create a migration
docker compose exec -it app alembic revision --autogenerate -m "my awesome comment"
```

### Pre-commit hooks

```shell
uv run pre-commit install -f
uv run pre-commit install --hook-type commit-msg
```

### Load testing

```shell
uv run locust -f scripts/locust/locustfile.py
```

## Testing

The suite runs against real Postgres instances provided by [testcontainers](https://testcontainers.com/), so Docker must be running. Coverage of `src/` is reported on every run and the test execution fails when it falls below **90%** (`--cov-fail-under=90` in `pyproject.toml`).
