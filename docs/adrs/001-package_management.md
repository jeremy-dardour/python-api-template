# ADR 001: Package management with uv

**Status:** Accepted (2026-06-05)

## Context

Developers, CI and container builds need consistent Python environments.

## Decision

Use uv to manage the interpreter, virtual environment and dependencies. Commit uv.lock.

## Rationale

One tool resolves and installs the project from pyproject.toml and its lockfile.

## Consequences

Changing dependencies updates the lockfile. CI can reject an out-of-date lockfile.
