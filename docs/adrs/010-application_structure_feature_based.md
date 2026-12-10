# ADR 010: Group application code by feature

**Status:** Accepted (2026-06-13)

**Supersedes:** [ADR 003](003-application_structure.md)

## Context

Adding a feature in the original layer-first layout scattered related changes across the repository.

## Decision

Group business code under src/app/<feature>/ and keep shared infrastructure in core/.

## Rationale

A vertical slice places the HTTP interface, use cases and persistence for one capability together.

## Consequences

Feature ownership is easier to trace. ADR 019 defines the file roles inside each business feature.
