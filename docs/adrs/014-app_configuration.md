# ADR 014: Load typed settings with pydantic-settings

**Status:** Accepted (2026-06-13). Amended 2026-12-11.

## Context

Configuration comes from the environment. It should be typed, validated and read in one place.

## Decision

Declare settings in one pydantic-settings model and read them through the cached `get_settings()` provider.

## Rationale

The model parses environment variables into typed fields and can validate combinations of them. It reads a local
`.env` file for development, and real environment variables take precedence. Pydantic is already a dependency.

## Alternatives

- **A plain Pydantic model:** would need code to read the environment.
- **python-dotenv:** loads `.env` files but does not type or validate values.
- **dynaconf:** supports layered sources and environments, which is more than one service needs.

## Consequences

Every environment requires `DATABASE_URL` when the application starts. The field itself is optional, so code that
needs no database can be imported and tested without it. Production also rejects `DEBUG=true`. Settings are cached per
process, so a change needs a restart and tests must clear the cache.
