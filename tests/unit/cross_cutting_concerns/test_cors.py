import pytest
from httpx import ASGITransport, AsyncClient

from app.core.database import get_session
from app.main import app, fastapi_app


@pytest.mark.parametrize("origin", ["https://allowed.example", "https://other.example"])
async def test_cors_on_unhandled_error(origin: str, monkeypatch: pytest.MonkeyPatch) -> None:
    def unavailable() -> None:
        raise RuntimeError("Storage unavailable")

    monkeypatch.setattr(app, "allow_origins", ["https://allowed.example"])
    monkeypatch.setitem(fastapi_app.dependency_overrides, get_session, unavailable)
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/todos", headers={"Origin": origin, "X-Request-ID": "cors-test"})

    assert response.status_code == 500
    assert response.headers["content-type"] == "application/problem+json"
    assert response.headers["x-request-id"] == "cors-test"
    if origin == "https://allowed.example":
        assert response.headers["access-control-allow-origin"] == origin
        assert "Origin" in response.headers["vary"]
        assert "X-Request-ID" in response.headers["access-control-expose-headers"]
    else:
        assert "access-control-allow-origin" not in response.headers
