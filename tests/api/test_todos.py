from threading import get_ident

import pytest
from httpx import AsyncClient
from pydantic import TypeAdapter
from sqlalchemy import Engine, event

from app.todos.schemas import TodoRead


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


async def test_lookup_preserves_existing_identifier(client: AsyncClient) -> None:
    response = await client.get("/api/v1/todos/3f2504e0-4f89-11d3-9a0c-0305e82c3301")
    assert response.status_code == 200
    assert response.json()["name"] == "Buy groceries"


async def test_unknown_identifier_returns_problem_detail(client: AsyncClient) -> None:
    response = await client.get("/api/v1/todos/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/problem+json"


@pytest.mark.parametrize("endpoint", ["/api/v1/todos", "/api/v1/todos/3f2504e0-4f89-11d3-9a0c-0305e82c3301"])
async def test_todo_queries_run_off_the_event_loop(client: AsyncClient, endpoint: str) -> None:
    loop_thread = get_ident()
    query_threads: list[int] = []

    def record_query_thread(*_args: object) -> None:
        query_threads.append(get_ident())

    event.listen(Engine, "before_cursor_execute", record_query_thread)
    try:
        assert (await client.get(endpoint)).status_code == 200
    finally:
        event.remove(Engine, "before_cursor_execute", record_query_thread)
    assert query_threads
    assert loop_thread not in query_threads
