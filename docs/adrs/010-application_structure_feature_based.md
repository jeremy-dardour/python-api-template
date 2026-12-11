# ADR 010: Group application code by feature

**Status:** Accepted (2026-06-13)

**Supersedes:** [ADR 003](003-application_structure.md)

## Context

With a layer-first layout, adding the todos feature touched a router, service, repository, schema, model and
dependency directory. Navigation followed the layer instead of the change being made.

## Decision

Group business code under `src/app/<feature>/` and keep shared infrastructure in `core/`.

## Rationale

The HTTP interface, use cases and persistence for one capability usually change together, so they sit together. Adding
or removing a feature mostly means adding or removing one directory.

## Alternatives

- **Keep the layer-first layout:** reasonable while there are no domains. The todos feature made its cost visible.

## Consequences

Code shared by features needs a deliberate home: technical primitives go in `core/`, and collaboration between
features needs its own design. Routers and mapped models still have to be registered centrally. [ADR
019](019-business-feature-layers.md) defines the files inside a feature.
