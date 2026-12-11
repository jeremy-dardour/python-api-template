# Testing

Put a test in `tests/e2e/` if it queries the database, and in `tests/unit/` otherwise. Both layers share the
[HTTP client fixture](../../tests/conftest.py), which calls the app in process.

## End-to-end tests

For new or changed HTTP behavior, write the contract test first and confirm it fails for the expected reason.

For each endpoint, cover success and the applicable failures, such as invalid input, missing resources, violated
business rules, and authorization. Assert on the response status and body, relevant headers, and observable side
effects. A correct status with a wrong body is still a broken endpoint. Assert on what a client can observe, so a
refactoring that keeps the behavior keeps the tests green.

[The fixtures](../../tests/e2e/conftest.py) recreate a separate `_test` database at the start of a run, migrate it once,
and empty every mapped table after each test. Seed data in the tests that need it. Use dependency overrides through a
fixture with cleanup when substituting an external service.

## Unit tests

Use unit tests for business rules, pure transformations, and edge cases that are costly to exercise through HTTP. Start
with a failing test when the inputs and expected results are clear. Keep tests at the layer that owns the behavior and
use the existing interfaces. Cover thin delegation and routine persistence through end-to-end tests: a unit test for
each thin layer breaks on every signature change without catching more bugs.

To test a service rule, construct the service with a fake repository: a subclass that returns fixed records. Do not mock
the SQLAlchemy session. Such a test passes even when the query is wrong.

HTTP behavior that never queries belongs here too, such as headers, error rendering and OpenAPI. Prefer the real app and
a stable route such as `/health`. Use a minimal test app when the production app cannot supply the needed configuration
or route. A unit test that queries by mistake fails, because its database address is a closed port.

## Migrations

[The migration test](../../tests/e2e/test_migrations.py) fails when a model changes without a matching migration. Draft
one with `just migration-generate "description"` and review it before committing.

## Pitfalls

- Set overrides on `fastapi_app.dependency_overrides`. `app` is the CORS middleware that wraps `fastapi_app`, and has no
  overrides.
- Pass `raise_app_exceptions=False` to `ASGITransport` when asserting on a 500 response. By default HTTPX raises the
  exception in the test.
- `capture_logs()` replaces the processor chain, which drops bound values such as `request_id`. Pass
  `processors=[structlog.contextvars.merge_contextvars]` to keep them.
- `get_settings()` is cached. Call `get_settings.cache_clear()` after changing environment variables, and again during
  cleanup. `app.main` reads its settings at import, so build a separate app to test other startup settings.
- Emptying tables also removes reference data that a migration inserted. Seed that data in a fixture instead.
- A test that changes the schema must restore it in a `finally` block, because later tests use the same tables.
- One run at a time can use a worktree's test database. A second run fails or disturbs the first.
