# ADR 004: Use FastAPI for the HTTP API

**Status:** Accepted (2026-06-05)

## Context

The template needs typed HTTP endpoints, request validation and a machine-readable API contract.

## Decision

Use FastAPI with Pydantic and ASGI.

## Rationale

The same declared types drive validation and OpenAPI generation. Both synchronous and asynchronous handlers are
supported.

## Consequences

Routes and HTTP dependencies use FastAPI conventions. Framework-independent business logic stays in services.
