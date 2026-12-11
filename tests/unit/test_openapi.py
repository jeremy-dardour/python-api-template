from json import dumps

from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel, TypeAdapter

from app.core.api import Api
from app.core.exception_handlers import register_exception_handlers
from app.core.problem_detail import PROBLEM_JSON, ValidationProblemDetail

OBJECT = TypeAdapter(dict[str, object])


def _object_at(document: object, *keys: str) -> dict[str, object]:
    for key in keys:
        document = OBJECT.validate_python(document)[key]
    return OBJECT.validate_python(document)


def test_openapi_preserves_explicit_422_responses_and_success_media_types() -> None:
    api = Api()
    custom = {"description": "Custom validation", "content": {"text/plain": {"schema": {"type": "string"}}}}

    def example(number: int) -> int:
        return number

    api.add_api_route("/example", example, responses={422: custom})
    responses = _object_at(api.openapi(), "paths", "/example", "get", "responses")
    assert responses["422"] == custom
    assert "application/json" in _object_at(responses, "200", "content")


async def test_default_validation_schema_matches_actual_errors(client: AsyncClient) -> None:
    invalid = await client.get("/api/v1/todos/invalid-uuid")
    assert invalid.status_code == 422
    assert invalid.headers["content-type"] == PROBLEM_JSON
    spec_response = await client.get("/openapi.json")
    assert spec_response.status_code == 200
    paths = _object_at(OBJECT.validate_json(spec_response.content), "paths")
    responses = _object_at(paths, "/api/v1/todos/{todo_id}", "get", "responses")
    for code in ("404", "422"):
        content = _object_at(responses, code, "content")
        assert set(content) == {PROBLEM_JSON}
        schema = _object_at(content, PROBLEM_JSON, "schema")
        required = TypeAdapter(list[str]).validate_python(schema["required"])
        assert {"title", "status", "detail"} <= set(required)
        assert '"$ref"' not in dumps(schema)

    validation = _object_at(responses, "422", "content", PROBLEM_JSON, "schema")
    assert "errors" in TypeAdapter(list[str]).validate_python(validation["required"])
    errors = _object_at(validation, "properties", "errors")
    assert errors["type"] == "array"
    assert _object_at(errors, "items")["required"] == ["field", "message", "type"]
    assert set(_object_at(responses, "200", "content")) == {"application/json"}
    assert "422" not in _object_at(paths, "/health", "get", "responses")
    assert set(_object_at(paths, "/ready", "get", "responses", "503", "content")) == {PROBLEM_JSON}
    assert "#/components/schemas/HTTPValidationError" not in dumps(paths)


async def test_validation_contract_covers_query_and_body() -> None:
    class Item(BaseModel):
        quantity: int

    def list_items(limit: int) -> int:
        return limit

    def create_item(item: Item) -> Item:
        return item

    api = Api()
    register_exception_handlers(api)
    api.add_api_route(
        "/items",
        list_items,
        methods=["GET"],
        openapi_extra={"responses": {"422": {"description": "Input could not be validated"}}},
    )
    api.add_api_route("/items", create_item, methods=["POST"])
    async with AsyncClient(transport=ASGITransport(app=api), base_url="http://test") as client:
        query = await client.get("/items?limit=many")
        body = await client.post("/items", json={"quantity": "many"})
        spec = await client.get("/openapi.json")

    paths = _object_at(OBJECT.validate_json(spec.content), "paths")
    assert _object_at(paths, "/items", "get", "responses", "422")["description"] == "Input could not be validated"
    for method, response, field in (("get", query, "query.limit"), ("post", body, "body.quantity")):
        assert response.status_code == 422
        assert response.headers["content-type"] == PROBLEM_JSON
        problem = ValidationProblemDetail.model_validate_json(response.content)
        assert problem.errors[0].field == field
        content = _object_at(paths, "/items", method, "responses", "422", "content")
        assert set(content) == {PROBLEM_JSON}
        assert problem.detail == "Request validation failed."

    assert "#/components/schemas/HTTPValidationError" not in dumps(paths)
