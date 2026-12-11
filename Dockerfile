# Dependabot reads only FROM lines, so uv needs its own stage to receive updates.
FROM ghcr.io/astral-sh/uv:0.13.14 AS uv

FROM python:3.13-slim

COPY --from=uv /uv /usr/local/bin/uv

# PYTHONUNBUFFERED: stream logs straight to stdout (the structured logging relies on this).
# PYTHONDONTWRITEBYTECODE: no .pyc writes at runtime, so the image stays read-only friendly.
# UV_COMPILE_BYTECODE: precompile during the build for faster cold starts.
# UV_LINK_MODE=copy: avoid hardlink warnings when installing from the build cache mount.
# UV_PYTHON_DOWNLOADS=0: never fetch a managed Python; use the image interpreter.
ENV ENVIRONMENT=production \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

RUN groupadd --system --gid 999 app && useradd --system --uid 999 --gid app app

WORKDIR /app

# Install dependencies first so this layer is cached until the lockfile changes.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# Then install the project itself against the cached dependency layer.
# README.md is required because pyproject sets it as the project `readme`.
COPY README.md ./
COPY src/ src/
COPY alembic.ini ./
COPY migrations/ migrations/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# Numeric, because Kubernetes cannot check a user name against runAsNonRoot.
USER 999

EXPOSE 8000

# No Docker HEALTHCHECK by design: orchestrators (Kubernetes, etc.) probe the /health and /ready
# endpoints directly and ignore it. Add one in docker-compose if you run plain Docker.

# Run the venv entrypoint directly: no uv resolution at boot, and it works cleanly as non-root.
# h11 caps the size of request headers. The default httptools parser does not, so a client could exhaust the
# container's memory by sending endless headers.
CMD [".venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--http", "h11"]
