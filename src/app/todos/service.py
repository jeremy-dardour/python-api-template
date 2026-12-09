from uuid import UUID

from app.core.errors import NotFoundError
from app.todos.models import Todo
from app.todos.repository import TodoRepository
from app.todos.schemas import TodoRead


class TodoService:
    def __init__(self, repository: TodoRepository) -> None:
        self._repository: TodoRepository = repository

    def get_all(self) -> list[TodoRead]:
        todos: list[Todo] = self._repository.get_all()
        return [self._to_schema(todo) for todo in todos]

    def get_by_id(self, todo_id: UUID) -> TodoRead:
        todo = self._repository.get_by_id(todo_id)
        if todo is None:
            raise NotFoundError(f"Todo {todo_id} does not exist.")
        return self._to_schema(todo)

    @staticmethod
    def _to_schema(todo: Todo) -> TodoRead:
        return TodoRead(
            id=todo.id,
            name=todo.name,
            status=todo.status,
        )
