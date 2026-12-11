from copy import deepcopy
from typing import cast, override

from fastapi import FastAPI
from pydantic.json_schema import JsonSchemaValue

from app.core.problem_detail import VALIDATION_ERROR_RESPONSE_EXAMPLE

_FASTAPI_VALIDATION_RESPONSE = {
    "description": "Validation Error",
    "content": {"application/json": {"schema": {"$ref": "#/components/schemas/HTTPValidationError"}}},
}


class Api(FastAPI):
    """FastAPI application with the project's OpenAPI response contract."""

    @override
    def openapi(self) -> JsonSchemaValue:
        """Publish the global request-validation handler's contract on validated routes."""
        if self.openapi_schema is not None:
            return self.openapi_schema
        document = super().openapi()
        paths = cast("dict[str, dict[str, JsonSchemaValue]]", document["paths"])
        for path in paths.values():
            for method, operation in path.items():
                if method not in {"get", "put", "post", "delete", "options", "head", "patch", "trace"}:
                    continue
                responses = cast("dict[str, JsonSchemaValue]", operation.get("responses", {}))
                if responses.get("422") == _FASTAPI_VALIDATION_RESPONSE:
                    responses["422"] = {
                        "description": "Validation Error",
                        **deepcopy(VALIDATION_ERROR_RESPONSE_EXAMPLE),
                    }
        return document
