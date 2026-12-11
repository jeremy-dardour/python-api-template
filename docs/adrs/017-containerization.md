# ADR 017: Ship a non-root production image

**Status:** Accepted (2026-06-22). Amended 2026-12-11.

## Context

Deployments need an image that contains the locked dependencies, starts quickly and runs without root.

## Decision

Build the image from `python:3.13-slim`, with uv copied from a pinned version of its official image. Install
dependencies in their own layer, run as a system user, and start the installed Uvicorn directly with production
settings.

## Rationale

The dependency layer is reused until `pyproject.toml` or the lockfile changes. Starting Uvicorn from the virtual
environment avoids any package resolution at boot. The runtime user does not own the installed files.

## Alternatives

- **A separate build stage for dependencies:** there is no compiler toolchain to leave behind today. Reconsider it if a
  dependency needs one.
- **`uv run` as the entrypoint:** checks the environment at boot and may try to write to it.
- **A Docker `HEALTHCHECK`:** Kubernetes ignores it and uses its own probes. Plain Docker users can add one in
  Compose.
- **A base image pinned by digest:** gives identical bases, at the cost of merging an update for every rebuild.

## Consequences

The lockfile fixes Python dependencies, but two builds can differ. The base tag moves as Debian and Python patch
releases land, and the build backend is not locked. Dependabot watches the base image and uv. It reads only `FROM`
lines, which is why uv has its own stage.

Each container runs one Uvicorn process, so scale by adding replicas. The deployment supplies `DATABASE_URL`, runs
migrations first, and probes `/health` for liveness and `/ready` for database connectivity. See [ADR
018](018-relational-persistence.md) for the release order.
