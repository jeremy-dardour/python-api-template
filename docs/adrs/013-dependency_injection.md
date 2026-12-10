# ADR 013: Wire dependencies with provider functions

**Status:** Accepted (2026-06-13)

## Context

Routes need request-scoped resources while services and repositories should be usable from plain Python.

## Decision

Construct repositories and services through provider functions in each feature's dependencies.py.

## Rationale

FastAPI manages request lifetimes. Ordinary constructors accept explicit arguments for other callers and tests.

## Consequences

Routes depend on the service provider. Changes to construction are localized to one wiring module.
