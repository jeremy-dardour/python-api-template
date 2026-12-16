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
from app.core.problem_detail import PROBLEM_JSON, REQUEST_VALIDATION_DETAIL, ValidationProblemDetail

OBJECT = TypeAdapter(dict[str, object])

DOMAIN_ERRORS: list[tuple[type[DomainError], int, str]] = [
    (NotFoundError, 404, "Not Found"),
    (ConflictError, 409, "Conflict"),
    (DomainValidationError, 422, "Validation Error"),
    (AuthorizationError, 403, "Forbidden"),
]


class Item(BaseModel):
    name: str


@pytest.fixture
async def error_client() -> AsyncGenerator[AsyncClient]:
    error_app = FastAPI()
    register_exception_handlers(error_app)
    errors = {error.__name__: error for error, _, _ in DOMAIN_ERRORS}

    async def _domain_error(name: str) -> None:
        raise errors[name]("The rule was broken.")

    async def _get_item(item_id: UUID, limit: int = 10) -> str:
        return f"{item_id}:{limit}"

    async def _create_item(item: Item) -> Item:
        return item

    async def _boom() -> None:
        raise RuntimeError("kaboom")

    async def _unauthenticated() -> None:
        raise HTTPException(status_code=401, detail="Not authenticated", headers={"WWW-Authenticate": "Bearer"})

    error_app.add_api_route("/domain/{name}", _domain_error, methods=["GET"])
    error_app.add_api_route("/items/{item_id}", _get_item, methods=["GET"])
    error_app.add_api_route("/items", _create_item, methods=["POST"])
    error_app.add_api_route("/boom", _boom, methods=["GET"])
    error_app.add_api_route("/unauthenticated", _unauthenticated, methods=["GET"])

    async with AsyncClient(
        transport=ASGITransport(app=error_app, raise_app_exceptions=False),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.mark.parametrize(("error", "status", "title"), DOMAIN_ERRORS)
async def test_domain_error_returns_problem_detail(
    error_client: AsyncClient, error: type[DomainError], status: int, title: str
) -> None:
    path = f"/domain/{error.__name__}"

    response = await error_client.get(path)

    assert response.status_code == status
    assert response.headers["content-type"] == PROBLEM_JSON
    assert OBJECT.validate_json(response.content) == {
        "type": "about:blank",
        "title": title,
        "status": status,
        "detail": "The rule was broken.",
        "instance": path,
    }


def test_domain_error_cannot_be_raised_directly() -> None:
    with pytest.raises(TypeError):
        _ = DomainError("should fail")


@pytest.mark.parametrize(
    ("method", "path", "body", "field"),
    [
        ("GET", "/items/not-a-uuid", None, "path.item_id"),
        ("GET", "/items/3f2504e0-4f89-11d3-9a0c-0305e82c3301?limit=many", None, "query.limit"),
        ("POST", "/items", {}, "body.name"),
    ],
)
async def test_invalid_request_lists_field_errors(
    error_client: AsyncClient, method: str, path: str, body: dict[str, object] | None, field: str
) -> None:
    response = await error_client.request(method, path, json=body)

    assert response.status_code == 422
    assert response.headers["content-type"] == PROBLEM_JSON
    problem = ValidationProblemDetail.model_validate_json(response.content)
    assert (problem.title, problem.status, problem.detail) == ("Validation Error", 422, REQUEST_VALIDATION_DETAIL)
    assert [error.field for error in problem.errors] == [field]


async def test_unhandled_error_hides_internals(error_client: AsyncClient) -> None:
    response = await error_client.get("/boom")

    assert response.status_code == 500
    assert response.headers["content-type"] == PROBLEM_JSON
    assert OBJECT.validate_json(response.content) == {
        "type": "about:blank",
        "title": "Internal Server Error",
        "status": 500,
        "detail": "An unexpected error occurred.",
        "instance": "/boom",
    }


async def test_http_exception_keeps_status_detail_and_headers(error_client: AsyncClient) -> None:
    response = await error_client.get("/unauthenticated")

    assert response.status_code == 401
    assert response.headers["content-type"] == PROBLEM_JSON
    assert response.headers["www-authenticate"] == "Bearer"
    assert OBJECT.validate_json(response.content) == {
        "type": "about:blank",
        "title": "Unauthorized",
        "status": 401,
        "detail": "Not authenticated",
        "instance": "/unauthenticated",
    }


async def test_unmatched_route_returns_problem_detail(client: AsyncClient) -> None:
    response = await client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.headers["content-type"] == PROBLEM_JSON
    assert OBJECT.validate_json(response.content)["instance"] == "/does-not-exist"


async def test_trailing_slash_does_not_redirect(client: AsyncClient) -> None:
    response = await client.get("/health/")

    assert response.status_code == 404


async def test_unsupported_method_keeps_allow_header(client: AsyncClient) -> None:
    response = await client.post("/health")

    assert response.status_code == 405
    assert response.headers["content-type"] == PROBLEM_JSON
    assert "GET" in response.headers["allow"]
