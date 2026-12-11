# ADR 004: Use FastAPI for the HTTP API

**Status:** Accepted (2026-06-05)

## Context

The template needs typed HTTP endpoints, request validation and a machine-readable API contract.

## Decision

Use FastAPI with Pydantic v2, served by Uvicorn.

## Rationale

The same type annotations drive validation, serialization and OpenAPI. Synchronous and asynchronous handlers can live
in one application. The size of its ecosystem makes it a low-risk default for a template reused across projects.

## Alternatives

- **Litestar:** stronger typing and more explicit dependency injection, but a smaller community and fewer
  integrations.
- **Django with Django Ninja:** suits data-centric applications. The full Django surface is more than this needs.
- **Flask:** mature, but validation, OpenAPI and async support have to be assembled.
- **Starlette alone:** the base FastAPI builds on. It leaves the same pieces to assemble.

## Consequences

Routers and dependency providers follow FastAPI conventions. Services and repositories stay free of FastAPI imports,
as described in [ADR 013](013-dependency_injection.md). Pydantic major upgrades affect the whole API contract.
