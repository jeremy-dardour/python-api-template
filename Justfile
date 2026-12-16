# Export .env so each worktree can choose its own ports.
set dotenv-load

setup:
    uv sync
    uv run prek install

dev:
    uv run uvicorn app.main:app --reload

start:
    uv run uvicorn app.main:app

lint:
    uv run ruff check .
    uv run python scripts/check_structure.py
    uv run python scripts/check_typing.py src tests scripts migrations seeders
    uv run python scripts/check_markdown_width.py

lint-fix:
    uv run ruff check . --fix

check-format:
    uv run ruff format . --check  --diff

format:
    uv run ruff format .

check-all:
    @just lint
    @just check-format
    @just check-types

fix-all:
    @just lint-fix
    @just format

check-types:
    uv run basedpyright

test: test-unit test-e2e

test-unit:
    ENVIRONMENT=development DEBUG=false uv run pytest tests/unit/

test-e2e: db-up
    ENVIRONMENT=development DEBUG=false uv run pytest tests/e2e/

test-coverage: db-up
    ENVIRONMENT=development DEBUG=false uv run pytest tests/ --cov=app --cov-report=term-missing --cov-fail-under=90

db-up:
    #!/usr/bin/env bash
    set -euo pipefail
    docker compose up -d --wait db
    # A VM-backed Docker engine can publish the port after the health check passes.
    for _ in {1..50}; do
        (: < "/dev/tcp/127.0.0.1/${POSTGRES_HOST_PORT:-5441}") 2>/dev/null && exit
        sleep 0.2
    done
    echo "PostgreSQL is healthy but its port is not reachable" >&2
    exit 1

migrate:
    uv run alembic upgrade head

# Execute a trusted seeder script against DATABASE_URL.
[positional-arguments]
seed path *args:
    uv run --locked python "$@"

migration-generate message:
    uv run alembic revision --autogenerate -m {{quote(message)}}

test-image:
    bash scripts/test-image.sh
