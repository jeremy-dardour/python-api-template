# ADR 015: Return typed successes and Problem Details errors

**Status:** Accepted (2026-06-16)

## Context

Clients need predictable success models, validation feedback and consistent error handling.

## Decision

Return bare Pydantic response models on success and RFC 9457 application/problem+json on errors. Put HTTP
metadata in headers.

## Rationale

Clients can deserialize the success model directly and use one error parser with an errors extension for invalid
fields.

## Consequences

The runtime error handlers and OpenAPI schema must agree. Declare the validation response centrally and document
feature-specific errors on the route.
