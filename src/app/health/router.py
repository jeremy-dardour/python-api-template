from fastapi import APIRouter

from app.health.dependencies import HealthServiceDep
from app.health.schemas import HealthResponse
from app.health.service import HealthService

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> HealthResponse:
    """Check process liveness independently of storage."""
    return HealthService.liveness()


@router.get("/ready")
def ready(service: HealthServiceDep) -> HealthResponse:
    """Check whether the application can reach the database."""
    return service.readiness()
