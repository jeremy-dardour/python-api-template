from app.health.errors import StorageUnavailableError
from app.health.repository import HealthRepository
from app.health.schemas import HealthResponse


class HealthService:
    def __init__(self, repository: HealthRepository) -> None:
        self._repository: HealthRepository = repository

    @staticmethod
    def liveness() -> HealthResponse:
        """Report that the process can handle a request."""
        return HealthResponse(status="ok")

    def readiness(self) -> HealthResponse:
        """Require database connectivity before admitting traffic."""
        if not self._repository.can_connect():
            raise StorageUnavailableError("Database is unavailable.")
        return HealthResponse(status="ok")
