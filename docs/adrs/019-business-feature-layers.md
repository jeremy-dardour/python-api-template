# ADR 019: Standardize business-feature layers

**Status:** Accepted (2026-12-10)

## Context

Contributors need to know where a change belongs, including the first operation on a new resource.

## Decision

Use router, service, repository, models, schemas and dependency wiring as the only layers in a business feature. Add
only the layers the feature needs. Enforce filenames and import direction in lint. Keep infrastructure endpoints
separate.

## Rationale

Consistent file roles make responsibilities and import direction predictable across features.

## Consequences

Simple features can have thin services. Direct cross-feature imports are prohibited. Propose a new
responsibility and update the standard and lint rule together if the existing roles no longer fit.
