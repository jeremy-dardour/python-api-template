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
- Reverse proxy limits on request size and duration
- Pagination
- Observability (tracing and metrics, e.g. OpenTelemetry)
- A chosen HTTP client library
- Secret management strategy

## Tools

<table>
<tr>
<th>
Tool
</th>
<th>
Role
</th>
<th>
Config
</th>
</tr>
<tr>
<td>
<a href="https://docs.astral.sh/uv/">uv</a>
</td>
<td>
Package manager, virtualenv, Python version
</td>
<td>
<code>pyproject.toml</code>
</td>
</tr>
<tr>
<td>
<a href="https://just.systems/">just</a>
</td>
<td>
Task runner
</td>
<td>
<code>Justfile</code>
</td>
</tr>
<tr>
<td>
<a href="https://fastapi.tiangolo.com/">FastAPI</a>
</td>
<td>
Web framework
</td>
<td>
—
</td>
</tr>
<tr>
<td>
<a href="https://docs.astral.sh/ruff/">Ruff</a>
</td>
<td>
Linter and formatter
</td>
<td>
<code>pyproject.toml</code> <code>[tool.ruff]</code>
</td>
</tr>
<tr>
<td>
<a href="https://docs.basedpyright.com/">basedpyright</a>
</td>
<td>
Type checker
</td>
<td>
<code>pyproject.toml</code> <code>[tool.basedpyright]</code>
</td>
</tr>
<tr>
<td>
<a href="https://github.com/j178/prek">prek</a>
</td>
<td>
Pre-commit hooks (Ruff, project lint scripts, basedpyright)
</td>
<td>
<code>prek.toml</code>
</td>
</tr>
<tr>
<td>
<a href="https://docs.pytest.org/">pytest</a>
</td>
<td>
Test runner (+ <code>pytest-cov</code> for coverage)
</td>
<td>
<code>pyproject.toml</code> <code>[tool.pytest.ini_options]</code>
</td>
</tr>
<tr>
<td>
<a href="https://docs.github.com/actions">GitHub Actions</a>
</td>
<td>
CI (lint, format, types, tests, release image)
</td>
<td>
<code>.github/workflows/</code>
</td>
</tr>
</table>

## Prerequisites

Install [uv](https://docs.astral.sh/uv/getting-started/installation/):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Install [just](https://just.systems/man/en/installation.html).

Install Docker with Compose for the local database, the end-to-end tests and the image test. Unit tests run without it.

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

### Several worktrees at once

Each worktree needs its own `.env`. Copy `.env.example`, then give `UVICORN_PORT` and `POSTGRES_HOST_PORT` values that
no other worktree uses. `DATABASE_URL` follows the PostgreSQL port and database name. Compose names each server after
its folder, so worktrees with different folder names keep separate data. The tests use the worktree's own server. Run
`docker compose down -v` before deleting a worktree to remove its data.

### Configuration

Set `DATABASE_URL` to a PostgreSQL connection URL with the `postgresql+psycopg` scheme. Unknown variables in `.env` are
ignored, so check the spelling if a setting has no effect.

`POSTGRES_DB` names the local database. PostgreSQL creates it only when its volume is empty. After changing the name,
run `docker compose down -v`, which deletes the local data, then `just db-up` and `just migrate`. To keep existing
data, set `POSTGRES_DB` to the name the volume was created with.

The production image sets `ENVIRONMENT=production`, disables debug and interactive docs, and requires an explicit
`DATABASE_URL`. Run `.venv/bin/alembic upgrade head` once before starting workers.

Give the migration job a `DATABASE_URL` whose role owns the schema, and the API one whose role can only access data.
When the database is reached over an untrusted network, add `sslmode=verify-full` to the URL and point `sslrootcert` at
the server's CA certificate.

Schema migrations leave a new database empty. Use `just migration-generate "description"` to draft a revision.

To load optional demo data after migrating, run `just seed seeders/todos.py`. To import your existing Todo CSV, run
`just seed seeders/todos.py path/to/todos.csv`. The seeder preserves IDs and display order and skips existing IDs.
You can pass another trusted Python seeder script and its arguments to the same recipe.

`/health` checks the process. `/ready` checks database connectivity and returns 503 when the database is
unavailable.

## Running Commands

List available commands:

```bash
just --list
```

Recipes run their tools through `uv run`. To call a tool such as `alembic` directly, activate the virtual environment
first:

```bash
source .venv/bin/activate
```

## Testing

Unit tests in `tests/unit/` need no database. End-to-end tests in `tests/e2e/` use the local PostgreSQL server, in a
separate database named after `POSTGRES_DB` with a `_test` suffix, so they never touch development data. See the
[testing standard](docs/standards/testing.md).

```bash
just test           # run the whole suite
just test-unit      # unit tests only, without Docker
just test-e2e       # start PostgreSQL and run the end-to-end tests
just test-coverage  # start PostgreSQL and run the whole suite with coverage
just test-image     # exercise the production image against disposable PostgreSQL
```

Coverage is measured against the `app` package via `pytest-cov`.

## CI

The [checks workflow](.github/workflows/checks.yml) runs lint, the architecture checker, formatting, and type checks.
The [test workflow](.github/workflows/test.yml) runs the test suite with coverage on every pull request. The
[release image workflow](.github/workflows/test-image.yml) skips pull requests that touch only Markdown files or files
under `docs/` or `tests/`. All three workflows run on pushes to `main`. See the
[CI decision](docs/adrs/012-continuous_integration.md).

## Contributing

See [AGENTS.md](AGENTS.md) for development checks and links to the repository standards.
