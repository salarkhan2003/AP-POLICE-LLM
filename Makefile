.PHONY: help setup install backend frontend test lint format ingest demo clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Initial project setup (create venv, install deps)
	python -m venv .venv
	.venv\Scripts\activate && pip install -e ".[dev]"
	@echo "Setup complete. Activate venv: .venv\Scripts\activate"

install: ## Install project dependencies
	pip install -e ".[dev]"

ingest: ## Build FAISS demo index from data/public/
	python -m rag.ingestion.demo_ingest

demo: ## Start the demo (backend + frontend)
	@echo "1. Make sure .env has your GROQ_API_KEY"
	@echo "2. Run: make ingest (first time only)"
	@echo "3. Run: make backend"
	@echo "4. Run: make frontend (new terminal)"

backend: ## Run the backend server
	python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

frontend: ## Run the frontend dev server
	cd frontend && npm run dev

test: ## Run all tests
	pytest

test-backend: ## Run backend tests
	pytest tests/ -v

test-rag: ## Run RAG tests
	pytest tests/test_rag_components.py -v

test-preprocessing: ## Run preprocessing tests
	cd preprocessing && pytest tests/ -v

lint: ## Run linter
	ruff check .

format: ## Format code
	black .
	ruff check --fix .

clean: ## Clean build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true

clean-demo-index: ## Remove demo FAISS index (will be rebuilt on next ingest)
	rm -rf demo_index/

help-all: ## Show all available commands
	@echo "=== AP Police LLM Development Commands ==="
	@echo ""
	@$(MAKE) help
