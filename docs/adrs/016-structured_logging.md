# ADR 016: Correlate structured logs by request ID

**Status:** Accepted (2026-06-22). Amended 2026-12-11.

## Context

Access logs, exceptions and library logs must be searchable and traceable to one request, including requests that
crash.

## Decision

Use structlog on top of standard logging. Render JSON in production and console output in development. The logging
middleware clears the log context on entry, binds a request ID, and writes one access line in a `finally` block. The
ID is the incoming `X-Request-ID` if it has 1 to 128 letters, digits, dots, underscores or hyphens, and a new UUID
otherwise. A processor adds the service name and version.

## Rationale

Binding the ID once puts it on every later log line without passing it through function calls. Routing standard
logging through the same renderer gives Uvicorn and library logs the same format.

Starlette renders unhandled exceptions outside all user middleware. If the logging middleware removed the ID on exit,
it would be gone before that handler logs the traceback. Clearing on entry keeps requests separate and leaves the ID
bound when a request crashes. The `finally` block means a crash still gets its access line.

## Alternatives

- **`bound_contextvars` around the request:** tidier, but it unbinds the ID as the exception leaves the middleware.
- **Binding service fields at startup:** clearing the context on each request would remove them.
- **Standard logging with a JSON formatter:** request context and the two renderers would have to be built by hand.
- **loguru:** pleasant to use, but harder to combine with standard logging handlers.

## Consequences

The CORS middleware wraps the whole application so that browsers can read error responses. It answers preflight
requests before they reach the logging middleware, so preflights get no access line and no request ID.

Uvicorn's own access log is silenced to avoid duplicates. Clients choose their request IDs, so an ID is a correlation
hint and may not be unique. Trace and span IDs can be added as another processor when tracing is introduced.

A crash logs its traceback twice, both times with the request ID: as `unhandled_error` from the exception handler and as
`Exception in ASGI application` from Uvicorn.
