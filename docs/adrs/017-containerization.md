# ADR 017: Ship a non-root production image

**Status:** Accepted (2026-06-22)

## Context

Deployment needs a repeatable application image that boots with the installed dependencies and migrated
database.

## Decision

Build a single-stage Python slim image with pinned uv and a non-root runtime user. Run the installed Uvicorn
executable with production settings.

## Rationale

Installing locked dependencies in a separate layer improves rebuilds. The runtime can start without resolving
packages.

## Consequences

The deployment supplies DATABASE_URL and runs migrations before startup. The orchestrator probes /health for
liveness and /ready for database readiness. Revisit multi-stage builds if native build tools become necessary.
