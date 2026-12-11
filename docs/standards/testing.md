# Testing

## API tests

For new or changed HTTP behavior, write the contract test first and confirm it fails for the expected reason. Use the
shared [HTTP client fixture](../../tests/conftest.py), which starts the app with a freshly migrated PostgreSQL schema
per client in a disposable Docker container. Exercise the PostgreSQL release image separately with `just test-image`.

For each endpoint, cover success and the applicable failures, such as invalid input, missing resources, violated
business rules, and authorization. Assert on the response status and body, relevant headers, and observable side
effects. A correct status with a wrong body is still a broken endpoint. Assert on what a client can observe, so a
refactoring that keeps the behavior keeps the tests green.

The database starts migrated and empty. Seed it in the tests that need state. Use dependency overrides through a fixture
with cleanup when substituting an external service or isolating a handler.

For middleware and error handling, prefer the real app and a stable route such as `/health`. Use a minimal test app when
the production app cannot supply the needed configuration or route.

## Unit tests

Use unit tests for business rules, pure transformations, and edge cases that are costly to exercise through HTTP. Start
with a failing test when the inputs and expected results are clear. Keep tests at the layer that owns the behavior and
use the existing interfaces. Cover thin delegation, HTTP wiring, schema validation, and routine persistence through API
tests: a unit test for each thin layer breaks on every signature change without catching more bugs.

## Migrations

[The migration test](../../tests/test_migrations.py) fails when a model changes without a matching migration. Draft one
with `just migration-generate "description"` and review it before committing.

## Pitfalls

- Set overrides on `api.dependency_overrides`. `app` is the CORS middleware that wraps `api`, and has no overrides.
- Pass `raise_app_exceptions=False` to `ASGITransport` when asserting on a 500 response. By default HTTPX raises the
  exception in the test.
- `capture_logs()` replaces the processor chain, which drops bound values such as `request_id`. Pass
  `processors=[structlog.contextvars.merge_contextvars]` to keep them.
- `get_settings()` is cached. Call `get_settings.cache_clear()` after changing environment variables, and again during
  cleanup. `app.main` reads its settings at import, so build a separate app to test other startup settings.
