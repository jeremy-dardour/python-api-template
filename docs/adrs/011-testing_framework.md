# ADR 011: Test over HTTP against real PostgreSQL

**Status:** Accepted (2026-06-13). Amended 2026-12-11.

## Context

Most defects in a small API sit where routing, validation, serialization, SQL and migrations meet. Tests need to cover
those joins and stay independent of each other.

## Decision

Use pytest, pytest-asyncio and HTTPX `AsyncClient` with `ASGITransport`. One disposable PostgreSQL container serves
the test session. Each client fixture creates a new schema, runs every Alembic migration in it, and drops it
afterwards. The suite also runs `alembic check` to catch models that have drifted from the migrations.

## Rationale

ASGI requests exercise the whole application in process, for synchronous and asynchronous handlers alike. Building
each schema from the migrations tests the same path a release uses. A schema per client lets application code commit
freely without leaking state into another test.

## Alternatives

- **SQLite:** needs no container, but differs from PostgreSQL in types, constraints, locking and DDL. Passing tests
  would say less about production.
- **Fake repositories:** fast, but they skip the queries and constraints most likely to be wrong. They remain useful
  for unit tests of business rules.
- **One schema with a rollback per test:** faster, but the test must own the connection and turn application commits
  into savepoints. That hides real transaction behavior.
- **Starlette's `TestClient`:** synchronous, so async tests would need a second client style.

## Consequences

Database-backed tests need Docker; pure unit tests do not. Each client fixture pays for all migrations, so reconsider
a template database or rollback if that time starts to dominate the suite. `ASGITransport` does not run the
application lifespan, so the fixture enters it explicitly. Process startup and networking are covered by the separate
image test. See the [testing standard](../standards/testing.md) for how to write tests.
