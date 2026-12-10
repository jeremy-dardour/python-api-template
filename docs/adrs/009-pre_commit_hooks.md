# ADR 009: Run pre-commit hooks with prek

**Status:** Accepted (2026-06-09)

## Context

Formatting and type errors should be discoverable before changes reach CI.

## Decision

Use prek to run the configured Ruff and basedpyright hooks at commit time.

## Rationale

It integrates with the Python toolchain and the existing pre-commit hook ecosystem.

## Consequences

Each checkout installs the hooks. CI also runs checks for commits made without local hooks.
