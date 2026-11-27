from app.providers.base import LLMProvider, T
from app.schemas.career_match import CareerMatchAnalysis


class MockLLMProvider(LLMProvider):

    def generate(self, prompt: str) -> str:
        return f"Mock LLM response for: {prompt}"

    def generate_structured(
        self,
        prompt: str,
        schema: type[T]
    ) -> T:
        if schema is not CareerMatchAnalysis:
            raise NotImplementedError(
                "Mock provider does not support this schema"
            )

        response_data = {
            "matched_required_skills": [
                "Java",
                "Spring Boot",
                "REST APIs"
            ],
            "undemonstrated_required_skills": [
                "PostgreSQL",
                "JUnit"
            ],
            "matched_preferred_skills": [
                "Docker"
            ],
            "undemonstrated_preferred_skills": [],
            "experience_analysis": (
                "Mock analysis of backend project experience."
            ),
            "recommendations": [
                "Practice PostgreSQL",
                "Improve unit testing skills with JUnit"
            ],
            "summary": (
                "Mock assessment for development and testing."
            )
        }

        return schema.model_validate(response_data)
