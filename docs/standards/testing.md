# Testing

## API tests

For new or changed HTTP behavior, write the contract test first and confirm it fails for the expected reason. Use the
shared [HTTP client fixture](../../tests/conftest.py), which starts the app with a freshly migrated PostgreSQL schema
per client in a disposable Docker container. Exercise the PostgreSQL release image separately with `just test-image`.

For each endpoint, cover success and the applicable failures, such as invalid input, missing resources, violated
business rules, and authorization. Assert on the response status and body, relevant headers, and observable side
effects. Seed the real database for cases that need state. Use `app.dependency_overrides` through a fixture with cleanup
when substituting an external service or isolating a handler.

For middleware and error handling, prefer the real app and a stable route such as `/health`. Use a minimal test app when
the production app cannot supply the needed configuration or route.

## Unit tests

Use unit tests for business rules, pure transformations, and edge cases that are costly to exercise through HTTP. Start
with a failing test when the inputs and expected results are clear. Keep tests at the layer that owns the behavior and
use the existing interfaces. Cover thin delegation, HTTP wiring, schema validation, and routine persistence through API
tests.
