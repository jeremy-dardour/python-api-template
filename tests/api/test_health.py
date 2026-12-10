from alembic import command
from alembic.config import Config
from httpx import AsyncClient
from sqlalchemy import create_engine

from app.core.config import get_settings


async def test_health_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_ready_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_unmigrated_database_is_unready_but_live(client: AsyncClient) -> None:
    command.downgrade(Config("alembic.ini"), "base")
    assert (await client.get("/ready")).status_code == 503
    assert (await client.get("/health")).status_code == 200


async def test_partial_todo_schema_is_unready(client: AsyncClient) -> None:
    engine = create_engine(get_settings().database_url.get_secret_value())
    try:
        with engine.begin() as connection:
            _ = connection.exec_driver_sql("ALTER TABLE todos DROP COLUMN name")
        assert (await client.get("/ready")).status_code == 503
        assert (await client.get("/health")).status_code == 200
    finally:
        engine.dispose()
