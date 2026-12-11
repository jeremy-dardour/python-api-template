# ADR 008: Use basedpyright for type checking

**Status:** Accepted (2026-06-09)

## Context

Type errors should surface before runtime, including at the boundaries with FastAPI, Pydantic and SQLAlchemy.

## Decision

Run basedpyright with `typeCheckingMode = "all"`, configured in `pyproject.toml`.

## Rationale

basedpyright follows Pyright's type analysis and adds stricter rules. It installs from PyPI, so uv locks it with the
other development tools. Turning on every rule at the start is cheaper than tightening an existing codebase later.

## Alternatives

- **mypy:** the most established option, with a plugin ecosystem. It was judged slower and weaker on Pydantic v2.
- **Pyright:** the upstream project. It is a Node.js package, so it needs a second package manager or a wrapper.
- **ty:** from the authors of uv and Ruff, and much faster. At evaluation it was at 0.0.x with no stability promise
  between releases. Reconsider it at 1.0.

## Consequences

Developers annotate everything and give a reason for each suppression. Libraries with incomplete types need narrowing
or a suppression that names the diagnostic. The wheel brings its own Node.js binaries, which makes the development
environment larger. The checker is a development tool, so replacing it would not affect the running application.
