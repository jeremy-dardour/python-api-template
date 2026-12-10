# ADR 011: Test HTTP behavior using pytest and HTTPX

**Status:** Accepted (2026-06-13)

## Context

The suite needs to exercise the HTTP contract in process and isolate dependencies at defined boundaries.

## Decision

Use pytest, pytest-asyncio and HTTPX AsyncClient with ASGITransport. Use FastAPI dependency overrides where
isolation is needed.

## Rationale

ASGI requests exercise routing, validation and serialization for both synchronous and asynchronous endpoints.

## Consequences

Manage application lifespan in the test fixture. A separate image test exercises actual process startup and
networking.
