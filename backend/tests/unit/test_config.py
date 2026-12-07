import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_production_rejects_default_secret_key() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, environment="production")


def test_production_rejects_short_secret_key() -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, environment="production", secret_key="curta")


def test_production_accepts_strong_secret_key() -> None:
    settings = Settings(_env_file=None, environment="production", secret_key="x" * 64)
    assert settings.secret_key == "x" * 64


def test_development_allows_default_secret_key() -> None:
    assert Settings(_env_file=None, environment="development").secret_key
