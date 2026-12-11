from fastapi.middleware.cors import CORSMiddleware

from app.core.api import Api
from app.core.config import get_settings
from app.core.database import lifespan
from app.core.exception_handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.core.middleware import RequestLoggingMiddleware, SecurityHeadersMiddleware
from app.core.router import api_router
from app.health.router import router as health_router

settings = get_settings()
setup_logging(
    json_output=settings.environment == "production",
    log_level=settings.log_level,
    # environment is intentionally omitted: it is a deployment fact the log shipper/collector
    # should tag, kept consistent across services rather than self-reported by the app.
    static_fields={
        "service": settings.app_name,
        "version": settings.app_version,
    },
)

fastapi_app = Api(
    lifespan=lifespan,
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    docs_url=settings.docs_url,
    redoc_url=settings.redoc_url,
    openapi_url=settings.openapi_url,
    # The redirect copies the Host header, and points to http:// behind a proxy that terminates TLS.
    redirect_slashes=False,
)

fastapi_app.add_middleware(SecurityHeadersMiddleware, environment=settings.environment)

fastapi_app.add_middleware(RequestLoggingMiddleware)

register_exception_handlers(fastapi_app)
fastapi_app.include_router(health_router)
fastapi_app.include_router(api_router, prefix=settings.api_prefix)

# Wrap the error renderer as well as the router, so allowed browser origins can read 500s.
app = CORSMiddleware(
    fastapi_app,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)
