# ADR 019: Standardize the files in a feature

**Status:** Accepted (2026-12-10). Amended 2026-12-11.

## Context

[ADR 010](010-application_structure_feature_based.md) groups code by feature. Contributors also need to know which
file a change belongs in and which imports are allowed.

## Decision

A feature may contain `router.py`, `service.py`, `repository.py`, `models.py`, `schemas.py`, `dependencies.py` and
`errors.py`. Add only the files it needs. A lint script checks filenames and import direction, and rejects imports
between features.

Services return the feature's Pydantic response schemas. Mapped database models stay inside the service and
repository.

Health follows the same layers. It is mounted outside the API prefix because the hosting platform calls it.

## Rationale

Fixed roles make a feature predictable to read and review, and a script applies the rule more reliably than review
does. Mapping to a schema in the service happens while the session is open, so a route cannot trigger a late query or
expose a column by accident.

## Alternatives

- **Return database models from services:** less code, but the API contract would follow the table, and serialization
  could query the database.
- **Return separate domain objects:** keeps services independent of the API, at the cost of a third set of types and
  another mapping for each resource.
- **Rely on review instead of a script:** no tool to maintain, but the boundaries would erode.

## Consequences

Services are coupled to the response format. A change to the API shape touches the service, and a background job that
calls the service receives API types. Introduce domain objects for a feature when a second kind of caller needs them.

Simple features have thin services. Work that spans features needs an agreed place before any import rule changes. The
script covers feature directories only, so `core/` and the top-level modules rely on review. To add a file role,
update the [structure standard](../standards/structure.md) and the script together.
