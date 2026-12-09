from pathlib import Path
from threading import get_ident

import pytest
from httpx import AsyncClient
from pydantic import TypeAdapter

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


@pytest.mark.parametrize(
    "endpoint",
    ["/api/v1/todos", "/api/v1/todos/3f2504e0-4f89-11d3-9a0c-0305e82c3301"],
)
async def test_todo_csv_reads_run_off_the_event_loop(
    client: AsyncClient, monkeypatch: pytest.MonkeyPatch, endpoint: str
) -> None:
    event_loop_thread = get_ident()
    read_threads: list[int] = []
    original_open = Path.open

    def track_open(path: Path, *, newline: str) -> object:
        read_threads.append(get_ident())
        return original_open(path, newline=newline)

    monkeypatch.setattr(Path, "open", track_open)
    response = await client.get(endpoint)

    assert response.status_code == 200
    assert read_threads
    assert event_loop_thread not in read_threads
