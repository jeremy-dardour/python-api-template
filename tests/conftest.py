import os
import subprocess
import time
from collections.abc import AsyncGenerator, Generator
from uuid import uuid4

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from psycopg import sql
from sqlalchemy.engine import make_url

from app.core.config import Settings, get_settings
from app.main import app

# ---------------------------------------------------------------------------
# HTTP client
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def postgres_url() -> Generator[str]:
    project = f"python-api-pytest-{uuid4().hex}"
    compose = ["docker", "compose", "-f", "compose.yaml", "-p", project]
    env = {**os.environ, "POSTGRES_HOST_PORT": "0"}

    def run(*args: str) -> str:
        # Arguments come from this fixture and the test project identifier.
        return subprocess.check_output([*compose, *args], env=env, text=True).strip()  # noqa: S603

    try:
        _ = run("up", "-d", "--wait", "db")
        address = run("port", "db", "5432")
        # A VM-backed Docker engine can publish the host port after its health check passes.
        deadline = time.monotonic() + 30
        while True:
            try:
                with psycopg.connect(f"postgresql://app:local@{address}/todos", connect_timeout=2):
                    break
            except psycopg.OperationalError:
                if time.monotonic() >= deadline:
                    raise
                time.sleep(0.1)
        yield f"postgresql+psycopg://app:local@{address}/todos"
    finally:
        _ = run("down", "-v")


@pytest.fixture(name="_database")
def migrated_database(postgres_url: str, monkeypatch: pytest.MonkeyPatch) -> Generator[None]:
    schema = f"test_{uuid4().hex}"
    url = make_url(postgres_url)
    admin_url = url.set(drivername="postgresql").render_as_string(hide_password=False)
    test_url = url.update_query_dict({"options": f"-csearch_path={schema}"})
    with psycopg.connect(admin_url, autocommit=True) as admin:
        identifier = sql.Identifier(schema)
        _ = admin.execute(sql.SQL("CREATE SCHEMA {}").format(identifier))
        try:
            monkeypatch.setenv("DATABASE_URL", test_url.render_as_string(hide_password=False))
            get_settings.cache_clear()
            command.upgrade(Config("alembic.ini"), "head")
            yield
        finally:
            get_settings.cache_clear()
            _ = admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(identifier))


@pytest.fixture
async def client(_database: None) -> AsyncGenerator[AsyncClient]:
    async with (
        app.router.lifespan_context(app),
        AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as ac,
    ):
        yield ac


# ---------------------------------------------------------------------------
# Settings override
# ---------------------------------------------------------------------------
# Swaps get_settings in dependency_overrides, so it only reaches routes that read
# settings at REQUEST time via SettingsDep. It cannot change values consumed at app
# construction (docs_url, redoc_url, openapi_url) — those are fixed on the FastAPI
# instance at import and need a freshly built app to vary.
# ---------------------------------------------------------------------------


@pytest.fixture
def override_settings(request: pytest.FixtureRequest) -> Generator[Settings]:
    """Inject custom Settings into routes that depend on SettingsDep.

    Two ways to use it:
        1. Defaults: request the fixture as-is and a default Settings() is injected.
               def test_x(client, override_settings): ...
        2. Custom values: parametrize indirectly with the values to override.
               @pytest.mark.parametrize("override_settings", [{"environment": "production"}], indirect=True)
               def test_x(client, override_settings): ...
    """
    test_settings = Settings.model_validate(getattr(request, "param", {}))
    app.dependency_overrides[get_settings] = lambda: test_settings
    yield test_settings
    del app.dependency_overrides[get_settings]


# ---------------------------------------------------------------------------
# Add shared factories, seeders, and other fixtures below as the project grows.
# ---------------------------------------------------------------------------
