from typing import Annotated

from pydantic import BaseModel, WithJsonSchema

PROBLEM_JSON = "application/problem+json"
REQUEST_VALIDATION_DETAIL = "Request validation failed."


class ProblemDetail(BaseModel):
    type: str = "about:blank"
    title: str
    status: int
    detail: str
    instance: str | None = None


class FieldError(BaseModel):
    field: str
    message: str
    type: str


class ValidationProblemDetail(ProblemDetail):
    # Inline the field schema so it resolves when embedded in an OpenAPI response.
    errors: list[
        Annotated[FieldError, WithJsonSchema(FieldError.model_json_schema(mode="serialization"), mode="serialization")]
    ]


NOT_FOUND_RESPONSE_EXAMPLE: dict[str, object] = {
    "content": {
        PROBLEM_JSON: {
            "schema": ProblemDetail.model_json_schema(mode="serialization"),
            "example": {
                "type": "about:blank",
                "title": "Not Found",
                "status": 404,
                "detail": "Resource does not exist.",
                "instance": "/api/v1/resource/123",
            },
        }
    },
}

SERVICE_UNAVAILABLE_RESPONSE_EXAMPLE: dict[str, object] = {
    "content": {
        PROBLEM_JSON: {
            "schema": ProblemDetail.model_json_schema(mode="serialization"),
            "example": {
                "type": "about:blank",
                "title": "Service Unavailable",
                "status": 503,
                "detail": "Database is unavailable.",
                "instance": "/ready",
            },
        }
    },
}

VALIDATION_ERROR_RESPONSE_EXAMPLE: dict[str, object] = {
    "content": {
        PROBLEM_JSON: {
            "schema": ValidationProblemDetail.model_json_schema(mode="serialization"),
            "example": {
                "type": "about:blank",
                "title": "Validation Error",
                "status": 422,
                "detail": REQUEST_VALIDATION_DETAIL,
                "instance": "/api/v1/resource",
                "errors": [
                    {
                        "field": "body.name",
                        "message": "Field required",
                        "type": "missing",
                    }
                ],
            },
        }
    },
}
