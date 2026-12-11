# ADR 015: Return bare successes and Problem Details errors

**Status:** Accepted (2026-06-16). Amended 2026-12-11.

## Context

Clients need predictable success bodies, field-level validation feedback and one way to read errors.

## Decision

Return the declared response type directly on success, without an envelope. Return errors as [RFC
9457](https://www.rfc-editor.org/rfc/rfc9457.html) Problem Details with `application/problem+json`. Put HTTP metadata
in headers. Pagination totals and cursors are part of the result, so they belong in the body.

## Rationale

Clients deserialize successes straight into their own types, and OpenAPI shows those types without a wrapper. Every
error shares the same core fields. Request validation adds an `errors` list with the location, message and type of
each problem.

## Alternatives

- **A `{"data": ..., "meta": ...}` envelope:** makes every client unwrap the body, for metadata that headers can
  carry.
- **JSON:API:** brings a resource model, query conventions and compound documents that this API does not need.
- **FastAPI defaults:** workable, but `detail` is a string for some errors and a list for others.

## Consequences

Handlers and OpenAPI can drift apart, so tests should check both. The application publishes the request validation 422
centrally. Routes declare their own errors, such as the 404 for a missing todo and the 503 from `/ready`.

Every error uses `about:blank` as its `type`, so clients can only branch on the status code. Define specific types if
they need to tell apart two errors with the same status. Two limits follow for 422 responses:

- The title is "Validation Error", although the RFC recommends the standard status phrase for `about:blank`.
- A broken business rule (`DomainValidationError`) also returns 422, but without `errors`. A route that raises it must
  declare a 422 response that covers both shapes.

See the [response standard](../standards/api-response-structure.md).
