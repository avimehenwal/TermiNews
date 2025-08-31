.PHONY: help install install-dev test test-cov lint format type-check clean build publish

help:  ## Show this help message
	@echo "TermiNews - Development Commands"
	@echo "================================"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install production dependencies
	uv sync

install-dev:  ## Install development dependencies
	uv sync --extra dev

test:  ## Run tests
	uv run pytest

test-cov:  ## Run tests with coverage
	uv run pytest --cov=termi_news --cov-report=html

lint:  ## Run linting checks
	uv run flake8 src/ tests/
	uv run black --check src/ tests/
	uv run isort --check-only src/ tests/

format:  ## Format code
	uv run black src/ tests/
	uv run isort src/ tests/

type-check:  ## Run type checking
	uv run mypy src/

clean:  ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/

build: clean  ## Build package
	uv run python -m build

publish: build  ## Build and publish to PyPI (requires credentials)
	uv run python -m twine upload dist/*

run:  ## Run the application
	uv run terminews

dev:  ## Run in development mode
	uv run python -m termi_news

check-all: lint type-check test  ## Run all checks
