# ADR 014: Load typed settings with pydantic-settings

**Status:** Accepted (2026-06-13)

## Context

The app needs consistent configuration across local and deployed environments.

## Decision

Declare typed fields in one Pydantic settings model and load it through a cached settings provider.

## Rationale

The model parses environment variables, supports local .env files and validates combinations before serving
requests.

## Consequences

Configuration errors fail startup. Production requires an explicit database URL and disallows debug mode.
