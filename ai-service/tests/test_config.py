import pytest
from pydantic import ValidationError

from app.core.config import Settings

@pytest.fixture(autouse=True)
def isolate_environment(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)

def test_default_provider_is_mock():
    settings = Settings(_env_file=None)

    assert settings.llm_provider == "mock"
    assert settings.gemini_api_key is None

def test_mock_provider_does_not_require_api_key():
    settings = Settings(
        _env_file=None,
        llm_provider="mock"
    )

    assert settings.llm_provider == "mock"
    assert settings.gemini_api_key is None

def test_gemini_provider_accepts_api_key():
    settings = Settings(
        _env_file=None,
        llm_provider="gemini",
        gemini_api_key="fake-test-key"
    )

    assert settings.llm_provider == "gemini"
    assert settings.gemini_api_key is not None
    assert settings.gemini_api_key.get_secret_value() == "fake-test-key"

@pytest.mark.parametrize("api_key", [None, "", "   "])
def test_gemini_provider_rejects_missing_api_key(api_key):
    with pytest.raises(
        ValidationError,
        match="GEMINI_API_KEY is required"
    ):
        Settings(
            _env_file=None,
            llm_provider="gemini",
            gemini_api_key=api_key
        )

def test_invalid_provider_is_rejected():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            llm_provider="unknown"
        )

def test_default_gemini_model():
    settings = Settings(_env_file=None)

    assert settings.gemini_model == "gemini-3.1-flash-lite"

def test_custom_gemini_model():
    settings = Settings(
        _env_file=None,
        llm_provider="gemini",
        gemini_api_key="fake-test-key",
        gemini_model="custom-test-model"
    )

    assert settings.gemini_model == "custom-test-model"

@pytest.mark.parametrize("model", ["", " ", "   "])
def test_gemini_provider_rejects_blank_model(model):
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            llm_provider="gemini",
            gemini_api_key="fake-test-key",
            gemini_model=model
        )

def test_gemini_model_can_be_loaded_from_environment(monkeypatch):
    monkeypatch.setenv("GEMINI_MODEL", "environment-test-model")

    settings = Settings(_env_file=None)

    assert settings.gemini_model == "environment-test-model"
