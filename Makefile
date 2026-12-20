.DEFAULT_GOAL := help

NETWORK := shared-observability-network
OSV_SCANNER := ghcr.io/ossf/osv-scanner:2

.PHONY: help setup lint lint-fix test audit contract contract-check migrate start stop status logs shell

help: ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Create the venv and install all dependencies (Python from .python-version)
	uv sync

lint: ## Check format, lint, types, architecture, and API contract
	uv run ruff format --check .
	uv run ruff check .
	uv run pyright
	PYTHONPATH=. uv run lint-imports
	$(MAKE) contract-check

lint-fix: ## Auto-fix lint issues and format the code
	uv run ruff format .
	uv run ruff check --fix .

test: ## Run the test suite (coverage below 90% fails the run)
	uv run pytest

audit: ## Scan dependencies for known vulnerabilities (OSV database)
	docker run --rm --network none -v "$(CURDIR)":/data $(OSV_SCANNER) scan --lock /data/uv.lock

contract: ## Regenerate contracts/openapi.json from the app schema
	mkdir -p contracts
	PYTHONPATH=. uv run python tools/export_openapi.py > contracts/openapi.json

contract-check: ## Fail if contracts/openapi.json is out of date
	PYTHONPATH=. uv run python tools/export_openapi.py | diff -u - contracts/openapi.json

migrate: ## Apply pending database migrations inside the app container
	docker compose run --rm app alembic upgrade head

start: ## Ensure the shared observability network exists, then build and start the stack
	docker network inspect $(NETWORK) >/dev/null 2>&1 || docker network create $(NETWORK)
	docker compose up -d --build

stop: ## Stop and remove the stack
	docker compose down

status: ## Show the status of the running services
	docker compose ps

logs: ## Follow the logs of all services (last 100 lines)
	docker compose logs -f --tail=100

shell: ## Open a shell inside the running app container
	docker compose exec -it app sh
