from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.todos.models import Todo


class TodoRepository:
    def __init__(self, session: Session) -> None:
        self._session: Session = session

    def get_all(self) -> list[Todo]:
        """Read todos in display order."""
        return list(self._session.scalars(select(Todo).order_by(Todo.position, Todo.id)))

    def get_by_id(self, todo_id: UUID) -> Todo | None:
        """Find a todo by primary key."""
        return self._session.get(Todo, todo_id)
