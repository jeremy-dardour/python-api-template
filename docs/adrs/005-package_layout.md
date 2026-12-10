# ADR 005: Install the application from src

**Status:** Accepted (2026-06-09)

## Context

Imports from the repository root can hide missing package configuration during tests.

## Decision

Place the app package in src/app and install it through the project build configuration.

## Rationale

Running against the installed package exposes packaging mistakes during development.

## Consequences

Developers must install the project before running tests or starting the API.
