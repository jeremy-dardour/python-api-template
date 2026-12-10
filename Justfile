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

# pytest exit 5 means "no tests collected" — treat it as success so recipes don't fail on empty test dirs.
# Each recipe uses a bash shebang so $? is captured in the same shell process that ran pytest.

test:
    #!/usr/bin/env bash
    ENVIRONMENT=development DEBUG=false uv run pytest tests/; ret=$?; [[ $ret -eq 0 || $ret -eq 5 ]]

test-unit:
    #!/usr/bin/env bash
    ENVIRONMENT=development DEBUG=false uv run pytest tests/unit/; ret=$?; [[ $ret -eq 0 || $ret -eq 5 ]]

test-api:
    #!/usr/bin/env bash
    ENVIRONMENT=development DEBUG=false uv run pytest tests/api/; ret=$?; [[ $ret -eq 0 || $ret -eq 5 ]]

test-coverage:
    #!/usr/bin/env bash
    ENVIRONMENT=development DEBUG=false uv run pytest tests/ --cov=app --cov-report=term-missing --cov-fail-under=90; ret=$?; [[ $ret -eq 0 || $ret -eq 5 ]] || exit "$ret"
    just test-image

db-up:
    docker compose up -d --wait db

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
