# CharuCo Calibration Makefile

.PHONY: help install install-dev test lint format type-check clean build docker docs serve-docs

# Default target
help:
	@echo "Available targets:"
	@echo "  install      Install package in production mode"
	@echo "  install-dev  Install package in development mode"
	@echo "  test         Run test suite"
	@echo "  lint         Run linting checks"
	@echo "  format       Format code with black and isort"
	@echo "  type-check   Run type checking with mypy"
	@echo "  clean        Clean build artifacts"
	@echo "  build        Build package"
	@echo "  docker       Build Docker images"
	@echo "  docs         Build documentation"
	@echo "  serve-docs   Serve documentation locally"
	@echo "  release      Build and upload package to PyPI"

# Installation
install:
	pip install -e .

install-dev:
	pip install -e .[dev,docs]

# Testing
test:
	pytest tests/ -v --cov=charuco_calibration --cov-report=html --cov-report=term-missing

test-fast:
	pytest tests/ -x --ff

# Code quality
lint:
	flake8 charuco_calibration tests
	black --check charuco_calibration tests
	isort --check-only charuco_calibration tests

format:
	black charuco_calibration tests
	isort charuco_calibration tests

type-check:
	mypy charuco_calibration --ignore-missing-imports

# Build and distribution
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -delete
	find . -name "*.pyc" -delete

build: clean
	python -m build

# Docker
docker:
	docker-compose build

docker-dev:
	docker-compose build charuco-dev

docker-gpu:
	docker-compose build charuco-gpu

docker-run:
	docker-compose up charuco-calibration

docker-dev-run:
	docker-compose up charuco-dev

docker-jupyter:
	docker-compose up jupyter

# Documentation
docs:
	cd docs && make html

serve-docs:
	cd docs/_build/html && python -m http.server 8000

docs-clean:
	cd docs && make clean

# Release
release: build
	twine check dist/*
	twine upload dist/*

# Development workflow
dev-setup: install-dev
	pre-commit install

dev-test: format type-check test

dev-clean: clean
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/

# Quick start targets
quick-test:
	python -m charuco_calibration.cli.generate --squares-x 7 --squares-y 5 --output test_board.png

demo:
	@echo "Generating demo CharuCo board..."
	charuco-generate --squares-x 8 --squares-y 6 --output demo_board.png --pdf --save-config demo_config.json
	@echo "Demo files created:"
	@echo "  - demo_board.png (board image)"
	@echo "  - demo_board.pdf (printable PDF)"
	@echo "  - demo_config.json (configuration)"

# CI/CD helpers
ci-install:
	pip install --upgrade pip wheel
	pip install -e .[dev]

ci-test: lint type-quick test

type-quick:
	mypy charuco_calibration --ignore-missing-imports --no-error-summary

# System setup (Ubuntu)
system-deps:
	sudo apt-get update
	sudo apt-get install -y \
		libgl1-mesa-glx \
		libglib2.0-0 \
		libsm6 \
		libxext6 \
		libxrender-dev \
		libgomp1

# Benchmarking
benchmark:
	python -m pytest tests/test_benchmark.py -v --benchmark-only

# Security
security:
	safety check
	bandit -r charuco_calibration

# All checks (pre-commit)
check-all: format lint type-check test security