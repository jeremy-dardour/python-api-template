from httpx import AsyncClient


async def test_health_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_unavailable_database_is_unready_but_live(client: AsyncClient) -> None:
    assert (await client.get("/ready")).status_code == 503
    assert (await client.get("/health")).status_code == 200
