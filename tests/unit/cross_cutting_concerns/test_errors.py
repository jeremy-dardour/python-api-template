from collections.abc import AsyncGenerator
from uuid import UUID

import pytest
from fastapi import FastAPI, HTTPException
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel, TypeAdapter

from app.core.errors import (
    AuthorizationError,
    ConflictError,
    DomainError,
    DomainValidationError,
    NotFoundError,
)
from app.core.exception_handlers import register_exception_handlers
from app.core.problem_detail import PROBLEM_JSON, ValidationProblemDetail

OBJECT = TypeAdapter(dict[str, object])


@pytest.fixture
async def error_client() -> AsyncGenerator[AsyncClient]:
    error_app = FastAPI()
    register_exception_handlers(error_app)

    async def _not_found() -> None:
        raise NotFoundError("Thing 123 does not exist.")

    async def _conflict() -> None:
        raise ConflictError("A thing with this name already exists.")

    async def _domain_validation() -> None:
        raise DomainValidationError("Name must not be empty.")

    async def _authorization() -> None:
        raise AuthorizationError("You do not have access to this resource.")

    async def _validate(item_id: UUID) -> dict[str, str]:
        return {"id": str(item_id)}

    class CreateBody(BaseModel):
        name: str

    async def _validate_body(body: CreateBody) -> dict[str, str]:
        return {"name": body.name}

    async def _boom() -> None:
        raise RuntimeError("kaboom")

    async def _http_exception() -> None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    async def _http_exception_with_headers() -> None:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    class SpecificNotFoundError(NotFoundError):
        pass

    async def _subclass_error() -> None:
        raise SpecificNotFoundError("Specific thing not found.")

    error_app.add_api_route("/not-found", _not_found, methods=["GET"])
    error_app.add_api_route("/conflict", _conflict, methods=["GET"])
    error_app.add_api_route("/domain-validation", _domain_validation, methods=["GET"])
    error_app.add_api_route("/authorization", _authorization, methods=["GET"])
    error_app.add_api_route("/validate/{item_id}", _validate, methods=["GET"])
    error_app.add_api_route("/validate-body", _validate_body, methods=["POST"])
    error_app.add_api_route("/boom", _boom, methods=["GET"])
    error_app.add_api_route("/http-exception", _http_exception, methods=["GET"])
    error_app.add_api_route("/http-exception-with-headers", _http_exception_with_headers, methods=["GET"])
    error_app.add_api_route("/subclass-error", _subclass_error, methods=["GET"])

    async with AsyncClient(
        transport=ASGITransport(app=error_app, raise_app_exceptions=False),
        base_url="http://test",
    ) as ac:
        yield ac


class TestNotFoundError:
    async def test_returns_404_problem_detail(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/not-found")

        assert response.status_code == 404
        assert response.headers["content-type"] == PROBLEM_JSON
        body = OBJECT.validate_json(response.content)
        assert body["type"] == "about:blank"
        assert body["title"] == "Not Found"
        assert body["status"] == 404
        assert body["detail"] == "Thing 123 does not exist."
        assert body["instance"] == "/not-found"


class TestConflictError:
    async def test_returns_409_problem_detail(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/conflict")

        assert response.status_code == 409
        assert response.headers["content-type"] == PROBLEM_JSON
        body = OBJECT.validate_json(response.content)
        assert body["type"] == "about:blank"
        assert body["title"] == "Conflict"
        assert body["status"] == 409
        assert body["detail"] == "A thing with this name already exists."


class TestDomainValidationError:
    async def test_returns_422_problem_detail(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/domain-validation")

        assert response.status_code == 422
        assert response.headers["content-type"] == PROBLEM_JSON
        body = OBJECT.validate_json(response.content)
        assert body["type"] == "about:blank"
        assert body["title"] == "Validation Error"
        assert body["status"] == 422
        assert body["detail"] == "Name must not be empty."


class TestAuthorizationError:
    async def test_returns_403_problem_detail(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/authorization")

        assert response.status_code == 403
        assert response.headers["content-type"] == PROBLEM_JSON
        body = OBJECT.validate_json(response.content)
        assert body["type"] == "about:blank"
        assert body["title"] == "Forbidden"
        assert body["status"] == 403
        assert body["detail"] == "You do not have access to this resource."


class TestRequestValidationError:
    async def test_invalid_uuid_returns_422_with_field_errors(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/validate/not-a-uuid")

        assert response.status_code == 422
        assert response.headers["content-type"] == PROBLEM_JSON
        body = OBJECT.validate_json(response.content)
        assert body["type"] == "about:blank"
        assert body["title"] == "Validation Error"
        assert body["status"] == 422
        assert body["detail"] == "Request validation failed."
        problem = ValidationProblemDetail.model_validate_json(response.content)
        assert problem.errors[0].field == "path.item_id"

    async def test_body_validation_includes_source_prefix(self, error_client: AsyncClient) -> None:
        response = await error_client.post(
            "/validate-body",
            json={},
        )

        assert response.status_code == 422
        problem = ValidationProblemDetail.model_validate_json(response.content)
        assert problem.errors[0].field == "body.name"


class TestUnhandledError:
    async def test_returns_500_problem_detail(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/boom")

        assert response.status_code == 500
        assert response.headers["content-type"] == PROBLEM_JSON
        body = OBJECT.validate_json(response.content)
        assert body["type"] == "about:blank"
        assert body["title"] == "Internal Server Error"
        assert body["status"] == 500
        assert body["detail"] == "An unexpected error occurred."

    async def test_does_not_leak_internals(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/boom")

        body = OBJECT.validate_json(response.content)
        assert "kaboom" not in str(body["detail"])
        assert "traceback" not in str(body).lower()


class TestHTTPException:
    async def test_unmatched_route_returns_problem_detail(self, client: AsyncClient) -> None:
        response = await client.get("/does-not-exist")

        assert response.status_code == 404
        assert response.headers["content-type"] == PROBLEM_JSON
        assert OBJECT.validate_json(response.content)["instance"] == "/does-not-exist"

    async def test_trailing_slash_does_not_redirect(self, client: AsyncClient) -> None:
        response = await client.get("/api/v1/hello-world/")

        assert response.status_code == 404

    async def test_unsupported_method_preserves_allow_header(self, client: AsyncClient) -> None:
        response = await client.post("/health")

        assert response.status_code == 405
        assert response.headers["content-type"] == PROBLEM_JSON
        assert "GET" in response.headers["allow"]

    async def test_returns_problem_detail(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/http-exception")

        assert response.status_code == 401
        assert response.headers["content-type"] == PROBLEM_JSON
        body = OBJECT.validate_json(response.content)
        assert body["type"] == "about:blank"
        assert body["title"] == "Unauthorized"
        assert body["status"] == 401
        assert body["detail"] == "Not authenticated"

    async def test_preserves_headers(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/http-exception-with-headers")

        assert response.status_code == 401
        assert response.headers["www-authenticate"] == "Bearer"


class TestDomainErrorSubclass:
    async def test_subclass_inherits_parent_status(self, error_client: AsyncClient) -> None:
        response = await error_client.get("/subclass-error")

        assert response.status_code == 404
        assert response.headers["content-type"] == PROBLEM_JSON
        body = OBJECT.validate_json(response.content)
        assert body["title"] == "Not Found"
        assert body["detail"] == "Specific thing not found."


class TestDomainErrorIsAbstract:
    def test_cannot_instantiate_directly(self) -> None:
        with pytest.raises(TypeError):
            _ = DomainError("should fail")
