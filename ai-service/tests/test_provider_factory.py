from unittest.mock import patch

import pytest

from app.core.config import Settings
from app.providers.base import LLMProvider
from app.providers.factory import create_llm_provider
from app.providers.gemini import GeminiLLMProvider
from app.providers.mock import MockLLMProvider


@pytest.fixture(autouse=True)
def isolate_environment(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)


def test_factory_creates_mock_provider():
    settings = Settings(
        _env_file=None,
        llm_provider="mock"
    )

    provider = create_llm_provider(settings)

    assert isinstance(provider, MockLLMProvider)
    assert isinstance(provider, LLMProvider)


def test_factory_creates_functional_provider():
    settings = Settings(
        _env_file=None,
        llm_provider="mock"
    )

    provider = create_llm_provider(settings)
    response = provider.generate("Test prompt")

    assert response == "Mock LLM response for: Test prompt"


@patch("app.providers.gemini.genai.Client")
def test_factory_creates_gemini_provider(mock_client_class):
    settings = Settings(
        _env_file=None,
        llm_provider="gemini",
        gemini_api_key="fake-test-key",
        gemini_model="test-model"
    )

    provider = create_llm_provider(settings)

    assert isinstance(provider, GeminiLLMProvider)
    assert isinstance(provider, LLMProvider)

    mock_client_class.assert_called_once_with(
        api_key="fake-test-key"
    )


@patch("app.providers.gemini.genai.Client")
def test_factory_creates_functional_gemini_provider(
    mock_client_class
):
    settings = Settings(
        _env_file=None,
        llm_provider="gemini",
        gemini_api_key="fake-test-key",
        gemini_model="test-model"
    )

    mock_client = mock_client_class.return_value
    mock_client.models.generate_content.return_value.text = (
        "Test AI response"
    )

    provider = create_llm_provider(settings)

    response = provider.generate("Test prompt")

    assert response == "Test AI response"

    mock_client.models.generate_content.assert_called_once_with(
        model="test-model",
        contents="Test prompt"
    )
