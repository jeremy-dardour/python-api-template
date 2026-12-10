from typing import Annotated

from pydantic import BaseModel, WithJsonSchema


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
    # Embed the nested type when documenting this schema under a custom response media type.
    errors: list[Annotated[FieldError, WithJsonSchema(FieldError.model_json_schema())]]


NOT_FOUND_RESPONSE_EXAMPLE: dict[str, object] = {
    "content": {
        "application/problem+json": {
            "schema": ProblemDetail.model_json_schema(),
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

VALIDATION_ERROR_RESPONSE_EXAMPLE: dict[str, object] = {
    "content": {
        "application/problem+json": {
            "schema": ValidationProblemDetail.model_json_schema(),
            "example": {
                "type": "about:blank",
                "title": "Validation Error",
                "status": 422,
                "detail": "Request body contains invalid fields.",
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
