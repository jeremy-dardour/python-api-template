import re
import time
import uuid
from collections.abc import Mapping
from http import HTTPStatus
from typing import cast, override

import structlog
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

logger = structlog.stdlib.get_logger()

# Every log line repeats the ID, so limit what a client can put in it.
_REQUEST_ID = re.compile(r"[A-Za-z0-9._-]{1,128}")


def _root_path(scope: Mapping[str, object]) -> str:
    root_path = scope.get("root_path")
    return root_path if isinstance(root_path, str) else ""


def response_headers(request: Request) -> dict[str, str]:
    """Share headers with Starlette's error handler outside the middleware stack."""
    # This helper owns the scope key and initializes it with the header dictionary.
    return cast("dict[str, str]", request.scope.setdefault("app.response_headers", {}))


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log method, path, status, duration, and request ID for every request."""

    @override
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Clear at entry instead of unbinding at exit. An unhandled exception unwinds past this
        # middleware out to Starlette's ServerErrorMiddleware (which runs outside all user
        # middleware and renders the 500); we want request_id still bound when its handler logs.
        # Clearing here keeps each request isolated without removing the binding on the error path.
        structlog.contextvars.clear_contextvars()
        request_id = request.headers.get("X-Request-ID", "")
        if not _REQUEST_ID.fullmatch(request_id):
            request_id = str(uuid.uuid4())
        response_headers(request)["X-Request-ID"] = request_id
        _ = structlog.contextvars.bind_contextvars(request_id=request_id)

        start = time.monotonic()
        status = HTTPStatus.INTERNAL_SERVER_ERROR
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            # finally, not except: every request, including crashes, gets exactly one access line.
            duration_ms = round((time.monotonic() - start) * 1000, 2)
            logger.info(
                "request",
                method=request.method,
                path=request.url.path,
                status=status,
                duration_ms=duration_ms,
            )


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Attach browser security headers to every response."""

    def __init__(self, app: ASGIApp, *, environment: str) -> None:
        super().__init__(app)
        self.environment: str = environment

    @override
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        headers = response_headers(request)
        headers.update(
            {
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "X-XSS-Protection": "0",
                "Content-Security-Policy": "default-src 'none'",
            }
        )
        if self.environment == "production":
            headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"

        response = await call_next(request)
        response.headers.update(headers)
        if (
            self.environment != "production"
            and request.url.path.removeprefix(_root_path(request.scope)) in {"/docs", "/docs/oauth2-redirect", "/redoc"}
            and response.headers.get("content-type", "").startswith("text/html")
        ):
            response.headers["Content-Security-Policy"] += (
                "; script-src 'unsafe-inline' https://cdn.jsdelivr.net"
                "; style-src 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com"
                "; font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https://fastapi.tiangolo.com"
                "; connect-src 'self'; worker-src blob:"
            )
        return response
