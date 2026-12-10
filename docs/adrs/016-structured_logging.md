# ADR 016: Correlate structured logs by request ID

**Status:** Accepted (2026-06-22)

## Context

Access logs, exceptions and library logs must be traceable across a request.

## Decision

Use structlog with standard-library integration. Clear request context on entry, bind an incoming or generated
request ID, and emit one access event in a finally block.

## Rationale

Context propagation supplies the same ID to downstream events, including the exception handler. A shared
processor adds stable service and version fields.

## Consequences

Production emits JSON and development uses a console renderer. The server returns the request ID on success and
failure; Uvicorn's duplicate access log is disabled.
