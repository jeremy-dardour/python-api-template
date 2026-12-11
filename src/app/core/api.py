from copy import deepcopy
from typing import TypeGuard, override

from fastapi import FastAPI
from pydantic.json_schema import JsonSchemaValue

from app.core.problem_detail import VALIDATION_ERROR_RESPONSE_EXAMPLE

_FASTAPI_VALIDATION_SCHEMA = "#/components/schemas/HTTPValidationError"
_HTTP_METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}


def _is_object(value: object) -> TypeGuard[dict[object, object]]:
    return isinstance(value, dict)


def _object_at(document: object, *keys: str) -> dict[object, object] | None:
    for key in keys:
        if not _is_object(document):
            return None
        document = document.get(key)
    return document if _is_object(document) else None


class Api(FastAPI):
    """FastAPI application with the project's OpenAPI response contract."""

    @override
    def openapi(self) -> JsonSchemaValue:
        """Publish the global request-validation handler's contract on validated routes."""
        if self.openapi_schema is not None:
            return self.openapi_schema
        document = super().openapi()
        paths = _object_at(document, "paths") or {}
        for path in paths.values():
            if not _is_object(path):
                continue
            for method, operation in path.items():
                if method not in _HTTP_METHODS:
                    continue
                validation = _object_at(operation, "responses", "422")
                if validation is None:
                    continue
                schema = _object_at(validation, "content", "application/json", "schema")
                if schema is not None and schema.get("$ref") == _FASTAPI_VALIDATION_SCHEMA:
                    validation.update(deepcopy(VALIDATION_ERROR_RESPONSE_EXAMPLE))
        return document
