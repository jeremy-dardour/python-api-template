from collections.abc import AsyncGenerator, Iterator
from contextlib import asynccontextmanager
from typing import Annotated, cast

from fastapi import Depends, FastAPI, Request
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Metadata shared by mapped models and Alembic."""


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncGenerator[None]:
    """Own one connection pool per application process."""
    engine = create_engine(get_settings().database_url.get_secret_value(), pool_pre_ping=True)
    application.state.engine = engine
    try:
        yield
    finally:
        engine.dispose()


def get_session(request: Request) -> Iterator[Session]:
    """Close the request session and roll back unfinished work on exit."""
    application = cast("FastAPI", request.app)
    engine = cast("Engine", application.state.engine)
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
