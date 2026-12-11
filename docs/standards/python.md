# Python

Ruff and basedpyright enforce most style and typing rules. This standard covers what they cannot check, and explains
the enforced rules whose fix is easy to get wrong.

## Naming and layout

- Use full words in names. `repository` is searchable and unambiguous; `repo` and `svc` are not.
- Define private helpers before the functions that call them, so a module reads from its parts to its public
  interface.
- Give public functions and methods a one-line docstring. State the purpose, side effect or constraint that the name
  and types do not show. FastAPI also publishes a handler's docstring in OpenAPI.

## Sync and async

- Use `def` for code that queries the database, including route handlers. The SQLAlchemy session is synchronous, so a
  query inside `async def` blocks the event loop and stalls every request in the process. FastAPI runs `def` handlers
  in a worker thread.
- Use `async def` for code that awaits, or for a handler that must not depend on a free worker thread, such as
  `/health`.

## Types

- Fix a type error where the wrong type originates. A cast or ignore at the call site hides the error from every other
  caller.
- Narrow dynamic framework values at the boundary, with `isinstance` or a Pydantic `TypeAdapter`, before passing them
  on.
- Repeat the annotation when a subclass overrides a class attribute. basedpyright requires it because a subclass
  further down could otherwise assign an incompatible type.
- When a framework typing gap leaves no clean fix, suppress the specific diagnostic on that line and explain why.
  Never disable `reportAny` for a file: it would also hide the next untyped value.

## Design

- Keep production code free of factories, flags and indirection that only tests use. Test through the existing
  interface.
