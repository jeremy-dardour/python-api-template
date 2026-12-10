# pyright: reportAny=false, reportUnusedFunction=false

from httpx import AsyncClient

from app.core.openapi import Api
from app.core.problem_detail import PROBLEM_JSON


def test_openapi_preserves_explicit_422_responses_and_success_media_types() -> None:
    api = Api()
    custom = {"description": "Custom validation", "content": {"text/plain": {"schema": {"type": "string"}}}}

    @api.get("/example", responses={422: custom})
    def example(number: int) -> int:
        return number

    responses = api.openapi()["paths"]["/example"]["get"]["responses"]
    assert responses["422"] == custom
    assert "application/json" in responses["200"]["content"]


async def test_default_validation_schema_matches_actual_errors(client: AsyncClient) -> None:
    invalid = await client.get("/api/v1/todos/invalid-uuid")
    assert invalid.status_code == 422
    assert invalid.headers["content-type"] == PROBLEM_JSON
    document = (await client.get("/openapi.json")).json()
    responses = document["paths"]["/api/v1/todos/{todo_id}"]["get"]["responses"]
    assert set(responses["422"]["content"]) == {PROBLEM_JSON}
    assert "errors" in responses["422"]["content"][PROBLEM_JSON]["schema"]["required"]
    assert "422" not in document["paths"]["/health"]["get"]["responses"]
