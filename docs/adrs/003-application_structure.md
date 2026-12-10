# ADR 003: Group the application by technical layer

**Status:** Accepted (2026-06-05)

**Superseded by:** [ADR 010](010-application_structure_feature_based.md)

## Context

The first version had few domains and needed a predictable project layout.

## Decision

Group routes, services and repositories in separate top-level directories.

## Rationale

A technical layer gave each class of responsibility a stable home before domains were known.

## Consequences

Working on one feature requires visiting several directories. ADR 010 later changed the grouping.
