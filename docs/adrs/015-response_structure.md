# 015 — Response Structure: RFC 9457 errors, bare domain models for success

- **Decision**: HTTP error handlers use RFC 9457 Problem Details with `application/problem+json`. Success responses
  return bare domain models. Metadata lives in HTTP headers.
- **Date**: 2026-06-16

## Problem

Projects built from this template need a documented response contract. Clients should be able to handle common errors
across endpoints and identify which fields failed request validation.

## Alternatives considered

- **RFC 9457 errors + bare domain models** (chosen)
- **RFC 9457 errors + custom `ApiResponse[T]` success envelope** (`{"data": ..., "meta": {...}}`)
- **JSON:API** — standard covering success and error shapes
- **FastAPI defaults only** — JSON errors with a `detail` member, bare models for success

## Rationale

- **A shared error shape helps clients reuse error handling.** Clients can parse the same core fields for domain, HTTP,
  and request validation errors. The request validation response adds an `errors` array with the field location,
  message, and error type so clients can display field-level feedback.
- **HTTP headers are the correct home for metadata.** `X-Request-Id`, `Link` (RFC 8288 pagination), `Deprecation` (RFC
  8594), `Date`, and `RateLimit-*` headers exist precisely for this purpose. Duplicating them in a JSON envelope ignores
  HTTP semantics.
- **No envelope means no fight with FastAPI.** `response_model` works natively, OpenAPI schemas reflect the actual
  domain types, and clients deserialize directly into typed objects without unwrapping.
- **RFC 9457 defines a standard format for HTTP errors.** It supplies the core fields, an extension mechanism, and the
  registered `application/problem+json` media type. The template uses an extension for field-level validation details.
  [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html)

## Rejected alternatives

- **`ApiResponse[T]` success envelope**: Creates a disparity — standard for errors, bespoke for success. The metadata it
  carries belongs in HTTP headers. Forces every client to unwrap `data` and makes OpenAPI schemas indirect.
- **JSON:API**: Heavyweight. Imposes a resource/relationship model, specific query parameter conventions, and compound
  document structure. Solves problems (hypermedia, content negotiation) this API doesn't have. Adopting it for the
  envelope alone is disproportionate.
- **OData**: Even heavier than JSON:API. Designed for queryable enterprise data services, not general-purpose APIs.
- **FastAPI defaults only** are viable. A client can handle both ordinary HTTP errors and validation errors in one
  parser by interpreting the different shapes of `detail`. The template chooses a shared set of core fields and a
  separate, documented `errors` extension for request validation. [FastAPI error
  handling](https://fastapi.tiangolo.com/tutorial/handling-errors/)

## Consequences

- The registered exception handlers emit Problem Details with `application/problem+json` and default `type` to
  `"about:blank"`
- The application declares the shared request-validation 422 schema once in OpenAPI. Routes declare feature-specific
  errors, such as a missing Todo, or an explicit response when their error contract differs. Test the runtime media type
  and schema together when changing this convention.
- Success responses return domain Pydantic models directly — no wrapper
- `app.core.exception_handlers` builds Problem Details from the status, title, and detail carried by domain exceptions
- `ProblemDetail` base model covers standard errors; `ValidationProblemDetail` subclass adds structured `errors` field
  for validation
- FastAPI's `RequestValidationError` is overridden to emit `ValidationProblemDetail` with per-field error details
- Catch-all handler returns generic 500 and logs the traceback
- Paginated list endpoints use a typed response model (e.g., `PaginatedResponse[T]`) with cursor/total fields — this is
  domain data, not metadata

---
