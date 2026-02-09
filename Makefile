SHELL := /bin/sh

.PHONY: help venv sync install generate embed classify docker-build docker-generate docker-embed docker-classify docker-logs lint clean

help:
	@echo "Available targets:"
	@echo "  make venv     - Create .venv with uv"
	@echo "  make sync     - Install project + dev dependencies with uv"
	@echo "  make install  - Install project dependencies with uv"
	@echo "  make generate - Generate synthetic FX message CSV"
	@echo "  make embed    - Run simple embedding demo"
	@echo "  make docker-build    - Build Docker image(s)"
	@echo "  make docker-generate - Run generator in Docker"
	@echo "  make docker-embed    - Run embedding demo in Docker"
	@echo "  make docker-classify - Run intent classifier in Docker"
	@echo "  make docker-logs     - Follow Docker Compose logs"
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

embed:
	uv run embed-demo

classify:
	uv run classify-intents

docker-build:
	DOCKER_BUILDKIT=1 docker buildx build --load -t twoway:latest .

docker-generate:
	docker compose run --rm generate

docker-embed:
	docker compose run --rm embed

docker-classify:
	docker compose run --rm classify

docker-logs:
	docker compose logs -f --tail=200

lint:
	uv run ruff check src

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
