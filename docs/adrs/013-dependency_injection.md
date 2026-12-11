# ADR 013: Wire dependencies with provider functions

**Status:** Accepted (2026-06-13)

## Context

Routes need request-scoped resources, while services and repositories should be usable from plain Python.

## Decision

Build repositories and services with provider functions in each feature's `dependencies.py`. Routes ask for the
service alias, and FastAPI resolves the rest. Service and repository constructors take plain arguments.

## Rationale

FastAPI manages request lifetimes in one wiring module per feature. A script or unit test can construct the same
classes directly.

## Alternatives

- **`Depends()` in service or repository constructors:** ties those classes to FastAPI.
- **Building the objects in each route:** puts construction in the HTTP layer and repeats it per endpoint.

## Consequences

Each layer adds a small provider and an `Annotated` alias. Tests can replace any provider through
`dependency_overrides`. The liveness route takes no provider, so probing it never opens a database session. See the
[FastAPI wiring standard](../standards/fast-api.md).
