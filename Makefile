.PHONY: help setup install backend frontend test lint format docker-up docker-down clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Initial project setup (create venv, install deps)
	python -m venv .venv
	.venv\Scripts\activate && pip install -e ".[dev]"
	@echo "Setup complete. Activate venv: .venv\Scripts\activate"

install: ## Install project dependencies
	pip install -e ".[dev]"

backend: ## Run the backend server
	cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend: ## Run the frontend dev server
	cd frontend && npm run dev

test: ## Run all tests
	pytest

test-backend: ## Run backend tests
	cd backend && pytest tests/ -v

test-rag: ## Run RAG tests
	cd rag && pytest tests/ -v

test-preprocessing: ## Run preprocessing tests
	cd preprocessing && pytest tests/ -v

test-evaluation: ## Run evaluation tests
	cd evaluation && pytest tests/ -v

lint: ## Run linter
	ruff check .

format: ## Format code
	black .
	ruff check --fix .

typecheck: ## Run type checking
	mypy backend/app/

docker-up: ## Start local development environment
	docker-compose -f deployment/compose/docker-compose.yml up -d

docker-down: ## Stop local development environment
	docker-compose -f deployment/compose/docker-compose.yml down

docker-logs: ## View docker logs
	docker-compose -f deployment/compose/docker-compose.yml logs -f

clean: ## Clean build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true

db-init: ## Initialize database schema
	cd backend && python -m app.core.database init

help-all: ## Show all available commands
	@echo "=== AP Police LLM Development Commands ==="
	@echo ""
	@$(MAKE) help
