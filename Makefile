.DEFAULT_GOAL := help

NETWORK := shared-observability-network
OSV_SCANNER_VERSION := 2.8.0
OSV_SCANNER := .tools/osv-scanner-$(OSV_SCANNER_VERSION)

# Settings requires APP_SECRET_KEY and APP_DB_PASSWORD (no in-code defaults).
# Provide non-secret test values so `lint` (contract export) and `test` can
# import the app without a real .env; real deployments set these via the
# environment. Pre-existing environment values always take precedence.
APP_SECRET_KEY ?= test-secret-key
APP_DB_PASSWORD ?= test-db-password
export APP_SECRET_KEY APP_DB_PASSWORD

.PHONY: help setup lint lint-fix test audit contract contract-check migrate start stop status logs shell

help: ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Create the venv and install all dependencies (Python from .python-version)
	uv sync

lint: ## Check format, lint, types, architecture, and API contract
	uv run ruff format --check .
	uv run ruff check .
	uv run pyright
	PYTHONPATH=src uv run lint-imports
	$(MAKE) contract-check

lint-fix: ## Auto-fix lint issues and format the code
	uv run ruff format .
	uv run ruff check --fix .

test: ## Run the test suite (coverage below 90% fails the run)
	uv run pytest

audit: ## Scan dependencies for known vulnerabilities (OSV database)
	@os="$(shell uname -s | tr '[:upper:]' '[:lower:]')"; \
	case "$$os" in linux|darwin) ;; *) echo "audit: unsupported OS: $$os" >&2; exit 1;; esac; \
	m="$(shell uname -m)"; \
	case "$$m" in x86_64|amd64) m=amd64;; arm64|aarch64) m=arm64;; *) echo "audit: unsupported architecture: $$m" >&2; exit 1;; esac; \
	asset="osv-scanner_"$$os"_"$$m; \
	if [ ! -x "$(OSV_SCANNER)" ]; then \
	  mkdir -p .tools; \
	  curl -fL --retry 3 "https://github.com/google/osv-scanner/releases/download/v$(OSV_SCANNER_VERSION)/$$asset" -o "$(OSV_SCANNER).tmp"; \
	  chmod +x "$(OSV_SCANNER).tmp" && mv "$(OSV_SCANNER).tmp" "$(OSV_SCANNER)"; \
	fi; \
	"$(OSV_SCANNER)" scan source --lockfile uv.lock

contract: ## Regenerate contracts/openapi.json from the app schema
	mkdir -p contracts
	PYTHONPATH=src uv run python tools/export_openapi.py > contracts/openapi.json

contract-check: ## Fail if contracts/openapi.json is out of date
	PYTHONPATH=src uv run python tools/export_openapi.py | diff -u - contracts/openapi.json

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
