# ADR 012: Run pull request checks on GitHub Actions

**Status:** Accepted (2026-06-13)

## Context

Formatting, lint, types and tests should provide repeatable signals before merging.

## Decision

Run separate jobs on pull requests and pushes to main using the same just recipes available locally.

## Rationale

Separate jobs report which gate failed and run in parallel on the repository host.

## Consequences

The test job requires Docker for database-backed tests and release-image verification.
