# ADR 006: Use just for project commands

**Status:** Accepted (2026-06-09)

## Context

Development and CI need the same commands for setup, checks and tests.

## Decision

Expose project tasks as just recipes and run Python tools through uv.

## Rationale

Recipes are small, discoverable with just --list, and keep tool invocation consistent.

## Consequences

Developers install just alongside uv. Changes to a shared recipe also affect CI.
