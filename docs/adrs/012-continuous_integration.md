# ADR 012: Run pull request checks on GitHub Actions

**Status:** Accepted (2026-06-13)

## Context

Formatting, lint, types and tests should provide repeatable signals before merging.

## Decision

Run static checks, coverage, and release-image verification in separate workflows using the same local just recipes.
Run all three workflows on pushes to main. On pull requests, always run static checks. Coverage excludes `docs/`
and Markdown files. Release-image verification also excludes `tests/`.

## Rationale

Separate jobs report which gate failed and run in parallel on the repository host.
A short list of excluded paths gives new build and runtime inputs coverage by default.

## Consequences

The coverage and release-image workflows both use Docker. Coverage runs database-backed tests, and the image workflow
exercises the container that ships.
