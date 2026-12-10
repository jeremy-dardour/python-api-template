from runpy import run_path

import pytest
from httpx import AsyncClient
from pydantic import TypeAdapter

from app.todos.schemas import TodoRead


@pytest.fixture
def seeded_todos(_database: None, monkeypatch: pytest.MonkeyPatch) -> None:
    """Seed the migrated database for Todo endpoint tests."""
    path = "seeders/todos.py"
    monkeypatch.setattr("sys.argv", [path])
    _ = run_path(path, run_name="__main__")


async def test_new_database_has_no_todos(client: AsyncClient) -> None:
    response = await client.get("/api/v1/todos")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.usefixtures("seeded_todos")
class TestGetTodosList:
    async def test_get_todos_list(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/todos")

        assert response.status_code == 200
        todos = TypeAdapter(list[TodoRead]).validate_python(response.json())

        assert isinstance(response.json(), list)

        assert len(todos) == 3
        assert todos[0].name == "Buy groceries"
        assert todos[0].status == "pending"
        assert todos[0].id is not None


@pytest.mark.usefixtures("seeded_todos")
async def test_lookup_preserves_existing_identifier(client: AsyncClient) -> None:
    response = await client.get("/api/v1/todos/3f2504e0-4f89-11d3-9a0c-0305e82c3301")
    assert response.status_code == 200
    assert response.json()["name"] == "Buy groceries"


async def test_unknown_identifier_returns_problem_detail(client: AsyncClient) -> None:
    response = await client.get("/api/v1/todos/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"
