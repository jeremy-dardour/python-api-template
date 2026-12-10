# ADR 008: Use basedpyright for type checking

**Status:** Accepted (2026-06-09)

## Context

The application needs strict checks across API schemas, framework dependencies and ordinary Python code.

## Decision

Run basedpyright using the project's Python development dependencies and pyproject.toml configuration.

## Rationale

It provides Pyright-compatible analysis and strict diagnostics through the existing uv workflow.

## Consequences

Developers maintain accurate annotations and explain unavoidable type suppressions.
