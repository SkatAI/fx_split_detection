SHELL := /bin/zsh

.PHONY: help venv sync install generate lint clean

help:
	@echo "Available targets:"
	@echo "  make venv     - Create .venv with uv"
	@echo "  make sync     - Install project + dev dependencies with uv"
	@echo "  make install  - Install project dependencies with uv"
	@echo "  make generate - Generate synthetic FX message CSV"
	@echo "  make lint     - Run ruff checks"
	@echo "  make clean    - Remove Python cache files"

venv:
	uv venv

sync: venv
	uv pip install -e ".[dev]"

install: venv
	uv pip install -e .

generate:
	uv run generate-messages --n-per-intent 10

lint:
	uv run ruff check src

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
