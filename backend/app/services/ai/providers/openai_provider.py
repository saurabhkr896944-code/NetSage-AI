from openai import OpenAI

from app.core.config import get_settings
from app.schemas.diagnosis import Diagnosis
from app.services.ai.providers.base import LLMProvider


class LLMProviderError(RuntimeError):
    """Raised when the LLM provider cannot generate a response."""


class OpenAIProvider(LLMProvider):
    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
    ) -> None:
        settings = get_settings()

        self.api_key = (
            api_key
            or settings.openai_api_key
            or settings.ai_api_key
        )

        self.model = (
            model
            or settings.openai_model
            or settings.ai_model
        )

        if not self.api_key:
            raise LLMProviderError(
                "OpenAI API key is not configured."
            )

        self.client = OpenAI(
            api_key=self.api_key,
        )

    def generate(self, prompt: str) -> str:
        try:
            response = self.client.responses.create(
                model=self.model,
                input=prompt,
                text={
                    "format": {
                        "type": "json_schema",
                        "name": "diagnosis",
                        "description": (
                            "Structured network troubleshooting "
                            "diagnosis produced by NetSage AI."
                        ),
                        "schema": Diagnosis.model_json_schema(),
                        "strict": True,
                    }
                },
            )
        except Exception as exc:
            raise LLMProviderError(
                "The LLM provider failed to generate a response."
            ) from exc

        if not response.output_text:
            raise LLMProviderError(
                "The LLM provider returned an empty response."
            )

        return response.output_text