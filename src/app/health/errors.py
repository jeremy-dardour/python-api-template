from app.core.errors import DomainError


class StorageUnavailableError(DomainError):
    status: int = 503
    title: str = "Service Unavailable"
