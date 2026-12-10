# python-api-template

Personal template for Python API projects.

## What's included

- FastAPI app with a feature-based structure
- PostgreSQL via SQLAlchemy, Psycopg, and Alembic
- Configuration via `pydantic-settings`
- Health and readiness endpoints (`/health`, `/ready`)
- Structured JSON logging with request correlation (`request_id`) and service metadata
- RFC 9457 error responses with global exception handling
- CORS (default-closed) and browser security headers (HSTS in production)
- Production `Dockerfile` (slim, non-root)
- CI on GitHub Actions and Dependabot update checks
- Opinionated tooling: uv, Ruff, basedpyright, prek, pytest
- Decisions recorded as ADRs in [docs/adrs/](./docs/adrs/)

## Not included (yet)

- Authentication and authorization
- Rate limiting
- Observability (tracing and metrics, e.g. OpenTelemetry)
- A chosen HTTP client library
- Secret management strategy

## Tools

| Tool | Role | Config |
|------|------|--------|
| [uv](https://docs.astral.sh/uv/) | Package manager, virtualenv, Python version | `pyproject.toml` |
| [just](https://just.systems/) | Task runner | `Justfile` |
| [FastAPI](https://fastapi.tiangolo.com/) | Web framework | — |
| [Ruff](https://docs.astral.sh/ruff/) | Linter and formatter | `pyproject.toml` `[tool.ruff]` |
| [basedpyright](https://docs.basedpyright.com/) | Type checker | `pyproject.toml` `[tool.basedpyright]` |
| [prek](https://github.com/j178/prek) | Pre-commit hooks (ruff + basedpyright) | `prek.toml` |
| [pytest](https://docs.pytest.org/) | Test runner (+ `pytest-cov` for coverage) | `pyproject.toml` `[tool.pytest.ini_options]` |
| [GitHub Actions](https://docs.github.com/actions) | CI (lint, format, types, tests) | `.github/workflows/ci.yml` |

## Prerequisites

Install [uv](https://docs.astral.sh/uv/getting-started/installation/):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Install [just](https://just.systems/man/en/installation.html).

## Setup

```bash
just setup
```

This installs dependencies and registers the pre-commit hooks. For local PostgreSQL, start Docker and run:

```bash
cp -n .env.example .env
just db-up
just migrate
just dev
```

Set `DATABASE_URL` to a PostgreSQL connection URL with the `postgresql+psycopg` scheme. The example uses port 5441 on localhost. The production image sets `ENVIRONMENT=production`, disables debug and interactive docs, and requires an explicit `DATABASE_URL`. Inject this connection URL into the migration job and API service. Run `.venv/bin/alembic upgrade head` once before starting workers. Schema migrations leave a new database empty. Run `just seed seeders/todos.py` for demo data or pass a Todo CSV path to the script. Use `just migration-generate "description"` to draft subsequent schema changes and review the generated migration.

`/health` checks the process. `/ready` also checks access to the migrated todos table and returns 503 when storage is unavailable. Database-backed tests require Docker. The pytest fixture starts one disposable PostgreSQL 17 server per pytest session, and Alembic migrates a fresh schema for each client fixture. Pure unit tests can run without Docker.

## Running Commands

List available commands:

```bash
just --list
```

Activate the virtual environment before running project commands:

```bash
source .venv/bin/activate
```

## Testing

Tests live in `tests/`, split into two layers (`unit/` and `api/`). The full rationale,
TDD workflow, and per-layer responsibilities are documented in
[docs/standards/testing.md](./docs/standards/testing.md).

```bash
just test           # run the whole suite
just test-unit      # unit tests only
just test-api       # API (black box) tests only
just test-coverage  # coverage plus the PostgreSQL image test (Docker required)
just test-image     # exercise the production image against disposable PostgreSQL
```

Coverage is measured against the `app` package via `pytest-cov`. The recipes treat
"no tests collected" (pytest exit code 5) as success, so an empty test directory does not
fail the run.

## CI

GitHub Actions runs lint, the architecture checker, formatting, type checks, and
tests, including the PostgreSQL release-image test. See the [CI workflow](.github/workflows/ci.yml)
and [CI decision](docs/adrs/012-continuous_integration.md).

## Contributing

See [AGENTS.md](AGENTS.md) for development checks and links to the repository standards.
