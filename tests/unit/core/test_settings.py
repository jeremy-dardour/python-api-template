import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_production_rejects_debug() -> None:
    with pytest.raises(ValidationError, match="DEBUG cannot be enabled in production"):
        _ = Settings(environment="production", debug=True)
