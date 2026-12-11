from alembic import command
from alembic.config import Config
from httpx import AsyncClient


async def test_ready_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_ready_checks_connectivity_without_a_migrated_schema(client: AsyncClient) -> None:
    config = Config("alembic.ini")
    command.downgrade(config, "base")
    try:
        assert (await client.get("/ready")).status_code == 200
    finally:
        command.upgrade(config, "head")
