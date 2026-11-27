from unittest.mock import patch

import pytest

from app.providers.gemini import GeminiLLMProvider

import json

from app.schemas.career_match import CareerMatchAnalysis

from pydantic import ValidationError


@patch("app.providers.gemini.genai.Client")
def test_gemini_provider_generates_response(mock_client_class):

    # Arrange
    mock_client = mock_client_class.return_value

    mock_client.models.generate_content.return_value.text = (
        "Java and Spring Boot are relevant skills."
    )

    provider = GeminiLLMProvider(
        api_key="fake-test-key",
        model="test-model"
    )

    # Act
    response = provider.generate("Analyze Java developer skills")

    # Assert
    assert response == "Java and Spring Boot are relevant skills."

    mock_client_class.assert_called_once_with(
        api_key="fake-test-key"
    )

    mock_client.models.generate_content.assert_called_once_with(
        model="test-model",
        contents="Analyze Java developer skills"
    )


@pytest.mark.parametrize("empty_response", [None, "", "   "])
@patch("app.providers.gemini.genai.Client")
def test_gemini_provider_rejects_empty_response(
    mock_client_class,
    empty_response
):
    # Arrange
    mock_client = mock_client_class.return_value

    mock_client.models.generate_content.return_value.text = (
        empty_response
    )

    provider = GeminiLLMProvider(
        api_key="fake-test-key",
        model="test-model"
    )

    # Act & Assert
    with pytest.raises(
        RuntimeError,
        match="Gemini returned an empty text response"
    ):
        provider.generate("Test prompt")

@patch("app.providers.gemini.genai.Client")
def test_gemini_provider_generates_structured_response(
    mock_client_class
):
    mock_client = mock_client_class.return_value

    response_data = {
        "matched_required_skills": [
            "Java",
            "Spring Boot"
        ],
        "undemonstrated_required_skills": [
            "PostgreSQL"
        ],
        "matched_preferred_skills": [
            "Docker"
        ],
        "undemonstrated_preferred_skills": [],
        "experience_analysis": "Relevant backend project.",
        "recommendations": [
            "Learn PostgreSQL"
        ],
        "summary": "Good Java backend foundation."
    }

    mock_client.models.generate_content.return_value.text = (
        json.dumps(response_data)
    )

    provider = GeminiLLMProvider(
        api_key="fake-test-key",
        model="test-model"
    )

    result = provider.generate_structured(
        "Analyze candidate profile",
        CareerMatchAnalysis
    )

    assert isinstance(result, CareerMatchAnalysis)
    assert result.model_dump() == response_data

    mock_client.models.generate_content.assert_called_once()

    call_kwargs = (
        mock_client.models.generate_content.call_args.kwargs
    )

    assert call_kwargs["model"] == "test-model"
    assert call_kwargs["contents"] == "Analyze candidate profile"

    config = call_kwargs["config"]

    assert config.response_mime_type == "application/json"
    assert (
        config.response_json_schema
        == CareerMatchAnalysis.model_json_schema()
    )

@patch("app.providers.gemini.genai.Client")
def test_gemini_provider_rejects_invalid_json(
    mock_client_class
):
    mock_client = mock_client_class.return_value

    mock_client.models.generate_content.return_value.text = (
        "This is not valid JSON"
    )

    provider = GeminiLLMProvider(
        api_key="fake-test-key",
        model="test-model"
    )

    with pytest.raises(ValidationError) as exc_info:
        provider.generate_structured(
            "Analyze candidate profile",
            CareerMatchAnalysis
        )

    assert exc_info.value.errors()[0]["type"] == "json_invalid"

@patch("app.providers.gemini.genai.Client")
def test_gemini_provider_rejects_schema_violation(
    mock_client_class
):
    mock_client = mock_client_class.return_value

    response_data = {
        "matched_required_skills": ["Java"],
        "undemonstrated_required_skills": ["PostgreSQL"],
        "matched_preferred_skills": ["Docker"],
        "undemonstrated_preferred_skills": [],
        "experience_analysis": "Relevant backend project.",
        "recommendations": ["Learn PostgreSQL"]
    }

    mock_client.models.generate_content.return_value.text = (
        json.dumps(response_data)
    )

    provider = GeminiLLMProvider(
        api_key="fake-test-key",
        model="test-model"
    )

    with pytest.raises(ValidationError) as exc_info:
        provider.generate_structured(
            "Analyze candidate profile",
            CareerMatchAnalysis
        )

    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["type"] == "missing"
    assert errors[0]["loc"] == ("summary",)

@patch("app.providers.gemini.genai.Client")
def test_gemini_provider_rejects_consistency_violation(
    mock_client_class
):
    mock_client = mock_client_class.return_value

    response_data = {
        "matched_required_skills": ["Java"],
        "undemonstrated_required_skills": ["java"],
        "matched_preferred_skills": ["Docker"],
        "undemonstrated_preferred_skills": [],
        "experience_analysis": "Relevant backend project.",
        "recommendations": ["Improve database skills"],
        "summary": "Good Java backend foundation."
    }

    mock_client.models.generate_content.return_value.text = (
        json.dumps(response_data)
    )

    provider = GeminiLLMProvider(
        api_key="fake-test-key",
        model="test-model"
    )

    with pytest.raises(ValidationError) as exc_info:
        provider.generate_structured(
            "Analyze candidate profile",
            CareerMatchAnalysis
        )

    errors = exc_info.value.errors()

    assert len(errors) == 1
    assert errors[0]["type"] == "value_error"
    assert "Duplicate or conflicting skill" in errors[0]["msg"]

@pytest.mark.parametrize(
    "empty_response",
    [None, "", "   ", "\n\t"]
)
@patch("app.providers.gemini.genai.Client")
def test_gemini_provider_rejects_empty_structured_response(
    mock_client_class,
    empty_response
):
    mock_client = mock_client_class.return_value

    mock_client.models.generate_content.return_value.text = (
        empty_response
    )

    provider = GeminiLLMProvider(
        api_key="fake-test-key",
        model="test-model"
    )

    with pytest.raises(
        RuntimeError,
        match="Gemini returned an empty structured response"
    ):
        provider.generate_structured(
            "Analyze candidate profile",
            CareerMatchAnalysis
        )
