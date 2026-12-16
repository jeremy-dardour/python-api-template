from typing import Annotated

from fastapi import Depends

from app.core.database import SessionDep
from app.health.repository import HealthRepository
from app.health.service import HealthService


def get_health_repository(session: SessionDep) -> HealthRepository:
    """Build the repository for this request."""
    return HealthRepository(session)


HealthRepositoryDep = Annotated[HealthRepository, Depends(get_health_repository)]


def get_health_service(repository: HealthRepositoryDep) -> HealthService:
    return HealthService(repository)


HealthServiceDep = Annotated[HealthService, Depends(get_health_service)]
