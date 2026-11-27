import pytest

from app.providers.base import LLMProvider
from app.providers.mock import MockLLMProvider

from app.schemas.career_match import CareerMatchAnalysis

from pydantic import BaseModel

def test_abstract_provider_cannot_be_instantiated():
    with pytest.raises(TypeError):
        LLMProvider()

def test_mock_provider_implements_llm_provider():
    provider = MockLLMProvider()

    assert isinstance(provider, LLMProvider)

def test_mock_provider_generates_response():
    provider = MockLLMProvider()
    prompt = "Hello CareerMatch AI"

    response = provider.generate(prompt)

    assert response == "Mock LLM response for: Hello CareerMatch AI"

def test_mock_provider_is_deterministic():
    provider = MockLLMProvider()
    prompt = "Analyze Java developer skills"

    first_response = provider.generate(prompt)
    second_response = provider.generate(prompt)

    assert first_response == second_response

def test_mock_provider_generates_structured_response():
    provider = MockLLMProvider()

    result = provider.generate_structured(
        "Analyze candidate profile",
        CareerMatchAnalysis
    )

    assert isinstance(result, CareerMatchAnalysis)

    assert result.matched_required_skills == [
        "Java",
        "Spring Boot",
        "REST APIs"
    ]

    assert result.undemonstrated_required_skills == [
        "PostgreSQL",
        "JUnit"
    ]

    assert result.matched_preferred_skills == [
        "Docker"
    ]

    assert result.undemonstrated_preferred_skills == []

    assert result.experience_analysis == (
        "Mock analysis of backend project experience."
    )

    assert result.recommendations == [
        "Practice PostgreSQL",
        "Improve unit testing skills with JUnit"
    ]

    assert result.summary == (
        "Mock assessment for development and testing."
    )

def test_mock_provider_structured_response_is_deterministic():
    provider = MockLLMProvider()

    first_result = provider.generate_structured(
        "Analyze Java developer profile",
        CareerMatchAnalysis
    )

    second_result = provider.generate_structured(
        "Analyze Java developer profile",
        CareerMatchAnalysis
    )

    third_result = provider.generate_structured(
        "Analyze Python developer profile",
        CareerMatchAnalysis
    )

    assert first_result == second_result
    assert first_result == third_result

def test_mock_provider_rejects_unsupported_schema():
    class UnsupportedSchema(BaseModel):
        message: str

    provider = MockLLMProvider()

    with pytest.raises(
        NotImplementedError,
        match="Mock provider does not support this schema"
    ):
        provider.generate_structured(
            "Generate a structured response",
            UnsupportedSchema
        )

def test_mock_provider_returns_independent_response_instances():
    provider = MockLLMProvider()

    first_result = provider.generate_structured(
        "Analyze candidate profile",
        CareerMatchAnalysis
    )

    second_result = provider.generate_structured(
        "Analyze candidate profile",
        CareerMatchAnalysis
    )

    assert first_result == second_result
    assert first_result is not second_result

    first_result.matched_required_skills.append("Python")

    assert "Python" in first_result.matched_required_skills
    assert "Python" not in second_result.matched_required_skills

    assert second_result.matched_required_skills == [
        "Java",
        "Spring Boot",
        "REST APIs"
    ]
