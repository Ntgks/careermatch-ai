from app.core.config import Settings
from app.providers.base import LLMProvider
from app.providers.gemini import GeminiLLMProvider
from app.providers.mock import MockLLMProvider


def create_llm_provider(settings: Settings) -> LLMProvider:
    if settings.llm_provider == "mock":
        return MockLLMProvider()

    if settings.llm_provider == "gemini":
        if settings.gemini_api_key is None:
            raise ValueError("GEMINI_API_KEY is required")

        return GeminiLLMProvider(
            api_key=settings.gemini_api_key.get_secret_value(),
            model=settings.gemini_model
        )

    raise ValueError("Unsupported LLM provider")
