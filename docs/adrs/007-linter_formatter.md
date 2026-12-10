# ADR 007: Use Ruff for linting and formatting

**Status:** Accepted (2026-06-09)

## Context

Separate tools for formatting, imports and style require overlapping configuration.

## Decision

Use Ruff for Python linting, import sorting and formatting. Configure it in pyproject.toml.

## Rationale

One tool handles these checks and their automatic corrections.

## Consequences

Lint and formatting remain separate checks so a formatting failure is easy to identify.
