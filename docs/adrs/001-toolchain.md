# ADR 001: Build the toolchain on uv, just, Ruff and prek

**Status:** Accepted (2026-06-05). Amended 2026-12-11.

## Context

Developers, CI and container builds need the same Python environment, the same commands and the same checks.

## Decision

- uv manages the interpreter, virtual environment and dependencies. `uv.lock` is committed.
- The application lives in `src/app` and is installed as an editable package.
- just exposes every project task as a recipe. CI calls the same recipes.
- Ruff does linting, import sorting and formatting, configured in `pyproject.toml`.
- prek runs local commit hooks that call the locked tools through `uv run`, plus `just lint`.

Type checking has its own record in [ADR 008](008-type_checker.md).

## Rationale

One lockfile decides the version of every Python tool, so a commit hook and a CI job report the same problems. uv and
Ruff each replace several tools that would otherwise need separate configuration and upgrades. The `src` directory
keeps `app` from being importable just because a command runs at the repository root.

## Alternatives

- **pip with requirements files:** needs further tools for locking, environments and Python versions.
- **Poetry and PDM:** both work. Poetry adds a layer without enough benefit here, and PDM has a smaller community.
- **Make:** widely installed, but built for dependency graphs. Tabs and implicit rules get in the way of plain
  commands.
- **Flake8, Black and isort:** three tools to configure and keep compatible.
- **pre-commit:** the more established hook runner. prek supports the same kind of hooks and installs with the other
  development dependencies.

## Consequences

Developers install uv and just themselves, so the lockfile does not control those two versions. CI rejects an
out-of-date lockfile. Each clone needs `just setup` to install the hooks, and CI repeats the checks for commits made
without them. Editable installs, used locally and in the image, do not test the contents of a built wheel. Build one
in CI if the package is ever published.
