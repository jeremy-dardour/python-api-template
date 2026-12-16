from json import dumps

from httpx import AsyncClient
from pydantic import TypeAdapter

from app.core.api import Api
from app.core.exception_handlers import register_exception_handlers
from app.core.problem_detail import PROBLEM_JSON

OBJECT = TypeAdapter(dict[str, object])
FASTAPI_VALIDATION_SCHEMA = "#/components/schemas/HTTPValidationError"


def _object_at(document: object, *keys: str) -> dict[str, object]:
    for key in keys:
        document = OBJECT.validate_python(document)[key]
    return OBJECT.validate_python(document)


def _number(number: int) -> int:
    return number


def test_explicit_422_response_is_kept() -> None:
    api = Api()
    custom = {"description": "Custom validation", "content": {"text/plain": {"schema": {"type": "string"}}}}
    api.add_api_route("/example", _number, responses={422: custom})

    assert _object_at(api.openapi(), "paths", "/example", "get", "responses", "422") == custom


def test_custom_422_description_keeps_problem_detail_schema() -> None:
    api = Api()
    register_exception_handlers(api)
    api.add_api_route("/example", _number, openapi_extra={"responses": {"422": {"description": "Bad number"}}})

    validation = _object_at(api.openapi(), "paths", "/example", "get", "responses", "422")
    assert validation["description"] == "Bad number"
    assert set(_object_at(validation, "content")) == {PROBLEM_JSON}


async def test_error_responses_are_documented_as_problem_details(client: AsyncClient) -> None:
    response = await client.get("/openapi.json")

    paths = _object_at(OBJECT.validate_json(response.content), "paths")
    for path, method, code in (
        ("/api/v1/todos/{todo_id}", "get", "404"),
        ("/api/v1/todos/{todo_id}", "get", "422"),
        ("/ready", "get", "503"),
    ):
        content = _object_at(paths, path, method, "responses", code, "content")
        assert set(content) == {PROBLEM_JSON}
        # A reference inside an inline schema resolves against the document root, where its definition is missing.
        assert '"$ref"' not in dumps(content)
    assert "422" not in _object_at(paths, "/health", "get", "responses")
    assert FASTAPI_VALIDATION_SCHEMA not in dumps(paths)
