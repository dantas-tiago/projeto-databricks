.PHONY: help setup install run clean format lint test update-requirements

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $1, $2}'

setup: ## Install uv and setup development environment
	@bash setup.sh

install: ## Install dependencies with uv
	@echo "📦 Installing dependencies..."
	@uv sync
	@echo "✅ Dependencies installed!"

run: ## Run the Streamlit app locally
	@echo "🚀 Starting Streamlit app..."
	@uv run streamlit run app.py

clean: ## Clean up cache and temporary files
	@echo "🧹 Cleaning up..."
	@rm -rf .venv
	@rm -rf __pycache__
	@rm -rf .pytest_cache
	@rm -rf .ruff_cache
	@find . -type f -name '*.pyc' -delete
	@find . -type d -name '__pycache__' -delete
	@echo "✅ Cleaned!"

format: ## Format code with ruff
	@echo "🎨 Formatting code..."
	@uv run ruff format .
	@echo "✅ Code formatted!"

lint: ## Lint code with ruff
	@echo "🔍 Linting code..."
	@uv run ruff check .
	@echo "✅ Linting complete!"

test: ## Run tests (if available)
	@echo "🧪 Running tests..."
	@uv run pytest

update-requirements: ## Generate requirements.txt from pyproject.toml for Databricks
	@echo "📝 Updating requirements.txt..."
	@uv pip compile pyproject.toml -o requirements.txt
	@echo "✅ requirements.txt updated!"

add: ## Add a new dependency (usage: make add PACKAGE=package-name)
	@echo "➕ Adding $(PACKAGE)..."
	@uv add $(PACKAGE)
	@make update-requirements
	@echo "✅ $(PACKAGE) added!"

remove: ## Remove a dependency (usage: make remove PACKAGE=package-name)
	@echo "➖ Removing $(PACKAGE)..."
	@uv remove $(PACKAGE)
	@make update-requirements
	@echo "✅ $(PACKAGE) removed!"