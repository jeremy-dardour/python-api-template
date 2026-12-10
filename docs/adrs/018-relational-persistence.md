# ADR 018: Use PostgreSQL, synchronous SQLAlchemy and Alembic

**Status:** Accepted (2026-12-10)

## Context

API processes need durable shared storage and a versioned schema. Existing Todo IDs and ordering must survive
the transition from CSV.

## Decision

Use one SQLAlchemy session per database-backed request, synchronous handlers for blocking queries, and Alembic
migrations executed once per release.

## Rationale

Repositories share the session so the service can commit a complete use case atomically. FastAPI's worker
threads keep blocking calls off the event loop.

## Consequences

Closing the session releases its resources. Reads need no explicit commit. Reassess asynchronous access if
measurements show threads waiting on I/O limit concurrency.
