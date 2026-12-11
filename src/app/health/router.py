from fastapi import APIRouter

from app.core.problem_detail import SERVICE_UNAVAILABLE_RESPONSE_EXAMPLE
from app.health.dependencies import HealthServiceDep
from app.health.schemas import HealthResponse
from app.health.service import HealthService

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> HealthResponse:
    """Check process liveness independently of storage."""
    # Async keeps the probe responsive when slow queries occupy every worker thread.
    return HealthService.liveness()


@router.get("/ready", responses={503: SERVICE_UNAVAILABLE_RESPONSE_EXAMPLE})
def ready(service: HealthServiceDep) -> HealthResponse:
    """Check whether the application can reach the database."""
    return service.readiness()
