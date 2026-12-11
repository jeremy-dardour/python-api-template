from typing import Annotated

from fastapi import Depends

from app.core.database import SessionDep
from app.todos.repository import TodoRepository
from app.todos.service import TodoService


def get_todo_repository(session: SessionDep) -> TodoRepository:
    """Build the repository for this request."""
    return TodoRepository(session)


TodoRepositoryDep = Annotated[TodoRepository, Depends(get_todo_repository)]


def get_todo_service(repository: TodoRepositoryDep) -> TodoService:
    return TodoService(repository)


TodoServiceDep = Annotated[TodoService, Depends(get_todo_service)]
