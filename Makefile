.DEFAULT_GOAL := help

.PHONY: help setup lint lint-fix start stop status logs test test-coverage shell

help: ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

setup: ## Create the venv and install all dependencies (Python from .python-version)
	uv sync

lint: ## Check code quality (ruff) and types (pyright)
	uv run ruff check .
	uv run ruff format --check .
	uv run pyright

lint-fix: ## Auto-fix lint issues and format the code
	uv run ruff check --fix .
	uv run ruff format .

start: ## Build and start the stack (app + db) in the background
	docker compose up -d --build

stop: ## Stop and remove the stack (including debug-profile services)
	docker compose --profile '*' down

status: ## Show the status of the running services
	docker compose ps

logs: ## Follow the logs of all services (last 100 lines)
	docker compose logs -f --tail=100

test: ## Run the test suite (coverage below 90% fails the run)
	uv run pytest -q

test-coverage: ## Run the test suite and generate an HTML coverage report (htmlcov/index.html)
	uv run pytest -q --cov-report=html

shell: ## Open a shell inside the running app container
	docker compose exec -it app sh
