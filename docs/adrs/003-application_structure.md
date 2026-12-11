# ADR 003: Group the application by technical layer

**Status:** Superseded by [ADR 010](010-application_structure_feature_based.md) (2026-06-13). Accepted 2026-06-05.

## Context

The template starts with no known domains and needs a predictable layout.

## Decision

Group routers, services, repositories, schemas and models in separate top-level directories.

## Rationale

With no domains to organize around, technical responsibility is the only stable axis. Dependencies run one way:
routers call services, and services call repositories.

## Alternatives

- **Group by feature:** better for an application with many domains, but speculative while there are none.

## Consequences

Working on one feature means visiting several directories. Reconsider when that cost becomes visible.
