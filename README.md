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

Set `DATABASE_URL` to a PostgreSQL connection URL with the `postgresql+psycopg` scheme. The example uses port 5441 on localhost. The production image sets `ENVIRONMENT=production`, disables debug and interactive docs, and requires an explicit `DATABASE_URL`. Inject this connection URL into the migration job and API service. Run `.venv/bin/alembic upgrade head` once before starting workers. The initial migration imports IDs, statuses, and row order from `data/todos.csv`; keep any customized file in place for the first upgrade. Use `uv run alembic revision --autogenerate -m "description"` to draft subsequent schema changes and review the generated migration.

`/health` checks the process. `/ready` also checks access to the migrated todos table and returns 503 when storage is unavailable. The test suite migrates a fresh temporary SQLite database for each API client.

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

## CI/CD

Every pull request and every push to `main` runs lint, format, type-check, and tests on
GitHub Actions. The same `just` recipes run locally and in CI. See
[docs/ci-cd.md](./docs/ci-cd.md) for the goals, decisions, and cost-control measures.

## AI coding setup

The template ships with a configured workflow for [Claude Code](https://claude.com/claude-code):

- **[CLAUDE.md](./CLAUDE.md)** — project instructions Claude loads automatically: philosophy, technical and coding standards, naming conventions, and a project-level Memory section holding learned preferences.
- **Memory** — the `## Memory` section at the bottom of `CLAUDE.md` accumulates durable learnings (code style, coding practices, user preferences). Auto-memory is disabled; entries are added deliberately, usually at session close.
- **[scratchpad.md](./scratchpad.md)** — the per-session working doc for reasoning, decisions, feedback, and open questions. It carries a session-handoff block so a fresh session can resume after a crash. Cleared at session close.
- **`/close-session` skill** ([.claude/skills/close-session](./.claude/skills/close-session)) — end-of-session cleanup: commits pending work in logical groups, extracts learnings from the scratchpad into the `CLAUDE.md` Memory section, then clears the scratchpad.
