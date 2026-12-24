COMPOSE := docker compose
BACKEND := $(COMPOSE) run --rm --no-deps backend
WORKER := $(COMPOSE) run --rm --no-deps worker

.PHONY: help up down build logs ps test test-backend test-worker test-frontend lint fmt gen-api clean

help: ## List targets
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-15s %s\n", $$1, $$2}'

up: ## Start everything and wait until healthy
	$(COMPOSE) up -d --build --wait
	@echo "App: http://localhost:5173  API: http://localhost:8000/docs  RabbitMQ: http://localhost:15672"

down: ## Stop everything
	$(COMPOSE) down

build: ## Rebuild images
	$(COMPOSE) build

logs: ## Follow logs
	$(COMPOSE) logs -f

ps: ## Show service status
	$(COMPOSE) ps

test: test-backend test-worker test-frontend ## Run all tests

test-backend:
	$(BACKEND) pytest -q

test-worker:
	$(WORKER) pytest -q

test-frontend:
	cd frontend && npm test

lint: ## Lint and type-check everything
	$(BACKEND) sh -c "ruff check . && ruff format --check . && mypy app"
	$(WORKER) sh -c "ruff check . && ruff format --check . && mypy worker"
	cd frontend && npm run lint && npm run typecheck

fmt: ## Auto-format Python code
	$(BACKEND) sh -c "ruff check --fix . && ruff format ."
	$(WORKER) sh -c "ruff check --fix . && ruff format ."

gen-api: ## Regenerate frontend API types (backend must be running)
	cd frontend && npm run gen:api

clean: ## Stop everything and delete volumes
	$(COMPOSE) down -v
