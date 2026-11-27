from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):

    llm_provider: Literal["mock", "gemini"] = "mock"
    gemini_api_key: SecretStr | None = None
    gemini_model: str = Field(
        default="gemini-3.1-flash-lite",
        min_length=1
    )

    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True
    )

    @model_validator(mode="after")
    def validate_provider_configuration(self) -> "Settings":
        if self.llm_provider == "gemini":
            if (
                self.gemini_api_key is None
                or not self.gemini_api_key.get_secret_value().strip()
            ):
                raise ValueError(
                    "GEMINI_API_KEY is required when LLM_PROVIDER is gemini"
                )

            if not self.gemini_model.strip():
                raise ValueError(
                    "GEMINI_MODEL must not be blank"
                )

        return self
