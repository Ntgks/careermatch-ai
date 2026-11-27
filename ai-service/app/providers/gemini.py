from google import genai
from google.genai import types

from app.providers.base import LLMProvider, T


class GeminiLLMProvider(LLMProvider):

    def __init__(self, api_key: str, model: str):
        self._client = genai.Client(api_key=api_key)
        self._model = model

    def generate(self, prompt: str) -> str:
        response = self._client.models.generate_content(
            model=self._model,
            contents=prompt
        )

        if not response.text or not response.text.strip():
            raise RuntimeError(
                "Gemini returned an empty text response"
            )

        return response.text

    def generate_structured(
        self,
        prompt: str,
        schema: type[T]
    ) -> T:
        response = self._client.models.generate_content(
            model=self._model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=schema.model_json_schema()
            )
        )

        if not response.text or not response.text.strip():
            raise RuntimeError(
                "Gemini returned an empty structured response"
            )

        return schema.model_validate_json(response.text)
