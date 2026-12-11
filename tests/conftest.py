from collections.abc import AsyncGenerator, Generator

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import get_settings
from app.main import app, fastapi_app


@pytest.fixture
def database_url() -> str:
    """Point at a closed port, so a unit test that queries fails instead of reaching a real database."""
    return "postgresql+psycopg://127.0.0.1:1/unavailable"


@pytest.fixture(autouse=True)
def configured_database(database_url: str, monkeypatch: pytest.MonkeyPatch) -> Generator[None]:
    """Replace any DATABASE_URL from the shell or .env in every test."""
    monkeypatch.setenv("DATABASE_URL", database_url)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient]:
    async with (
        fastapi_app.router.lifespan_context(fastapi_app),
        AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as ac,
    ):
        yield ac
