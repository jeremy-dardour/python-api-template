# ADR 011: Test over HTTP against real PostgreSQL

**Status:** Accepted (2026-06-13). Amended 2026-12-11.

## Context

Most defects in a small API sit where routing, validation, serialization, SQL and migrations meet. Tests need to cover
those joins and stay independent of each other.

## Decision

Use pytest, pytest-asyncio and HTTPX `AsyncClient` with `ASGITransport`. Split the suite by what a test needs:

- **Unit tests** need no database. They include HTTP behavior that never queries.
- **End-to-end tests** use the local Compose PostgreSQL server, in a database of their own named with a `_test` suffix.

Each end-to-end run recreates that database and applies every Alembic migration once. Every mapped table is emptied
after each test. The suite also runs `alembic check` to catch models that have drifted from the migrations.

## Rationale

ASGI requests exercise the whole application in process, for synchronous and asynchronous handlers alike. Building the
tables from the migrations tests the same path a release uses. Emptying tables lets application code commit as it does
in production. Recreating the database removes any schema left by another branch, and the suffix keeps development data
out of reach.

## Alternatives

- **SQLite:** needs no server, but differs from PostgreSQL in types, constraints, locking and DDL. Passing tests would
  say less about production.
- **Fake repositories everywhere:** fast, but they skip the queries and constraints most likely to be wrong. They suit
  unit tests of business rules.
- **A rollback per test:** faster, but the test must own the connection and turn application commits into savepoints.
  That hides real transaction behavior.
- **A schema per test:** stronger isolation, but it repeats every migration for each test and relies on `search_path`.
- **A container per run:** isolates concurrent runs, but adds startup time to each run, and either container code or a
  library to maintain.
- **Starlette's `TestClient`:** synchronous, so async tests would need a second client style.

## Consequences

Unit tests run without Docker, and end-to-end tests need it. All end-to-end tests share the same tables, so a test that
changes the schema must restore it. Two runs in one worktree at the same time would collide, while separate worktrees
use separate servers. Running tests in parallel would need a database per worker. Emptying tables also removes reference
data inserted by a migration, so tests that need it must seed it.

`ASGITransport` does not run the application lifespan, so the fixture enters it explicitly. Process startup and
networking are covered by the separate image test. See the [testing standard](../standards/testing.md) for how to write
tests.
