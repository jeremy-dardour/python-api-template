# Python API template

This is an opinionated FastAPI template backed by PostgreSQL, SQLAlchemy, and Alembic. See [README.md](README.md) for
setup and [Justfile](Justfile) for commands.

## Changes

- Follow [application structure](docs/standards/structure.md) for feature layers and transaction ownership. Keep imports
  within the same feature or use the documented infrastructure and composition boundaries. Business features must never
  import one another directly.
- Propose any new kind of feature module before adding it. Update the structure standard and
  [checker](scripts/check_structure.py) together when the new module type is accepted.
- Follow the [FastAPI wiring](docs/standards/fast-api.md) and [response](docs/standards/api-response-structure.md)
  standards when changing HTTP routes. Follow the [testing standard](docs/standards/testing.md) when adding or changing
  behavior.
- Run `just check-all` and `just test` after code changes. Run `just test-image` for changes to PostgreSQL, migrations,
  or the release image. Report any check you could not run.
- Keep secrets out of commits. Follow the [commit format](docs/standards/commit-format.md) when committing.

## Python conventions

- Use `def` for synchronous work. Use `async def` when the implementation awaits or the framework requires an async
  callable.
- Use descriptive names, put private helpers before their callers, and give public functions and methods a one-line
  docstring.
- Repeat the annotation when overriding a typed class attribute. Fix type errors at the source and explain any
  suppression that remains necessary.

## Documentation

- Keep every line in tracked Markdown files at or below 120 characters.

- Record architectural tradeoffs in [ADRs](docs/adrs/decisions.md) and current rules in [standards](docs/standards/).
- Record completed work in [session logs](docs/sessions/) when closing a session.
