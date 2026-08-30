from unittest.mock import Mock, patch

from app.schemas.diagnosis import Diagnosis
from app.services.ai.providers.openai_provider import OpenAIProvider


def test_openai_provider_generates_text() -> None:
    mock_response = Mock()
    mock_response.output_text = "Test diagnosis"

    with patch(
        "app.services.ai.providers.openai_provider.OpenAI"
    ) as mock_openai:
        mock_client = mock_openai.return_value
        mock_client.responses.create.return_value = mock_response

        provider = OpenAIProvider(
            api_key="test-api-key",
            model="test-model",
        )

        result = provider.generate("Test prompt")

    assert result == "Test diagnosis"

    mock_client.responses.create.assert_called_once()

    call_kwargs = (
        mock_client.responses.create.call_args.kwargs
    )

    assert call_kwargs["model"] == "test-model"
    assert call_kwargs["input"] == "Test prompt"

    response_format = call_kwargs["text"]["format"]

    assert response_format["type"] == "json_schema"
    assert response_format["name"] == "diagnosis"
    assert response_format["strict"] is True
    assert response_format["schema"] == Diagnosis.model_json_schema()


def test_openai_provider_uses_settings_by_default() -> None:
    with patch(
        "app.services.ai.providers.openai_provider.OpenAI"
    ) as mock_openai:
        provider = OpenAIProvider()

    assert provider.api_key
    assert provider.model == "gpt-5-mini"

    mock_openai.assert_called_once_with(
        api_key=provider.api_key,
    )


def test_openai_provider_allows_dependency_injection() -> None:
    with patch(
        "app.services.ai.providers.openai_provider.OpenAI"
    ):
        provider = OpenAIProvider(
            api_key="injected-key",
            model="injected-model",
        )

    assert provider.api_key == "injected-key"
    assert provider.model == "injected-model"


def test_openai_provider_wraps_provider_errors() -> None:
    from app.services.ai.providers.openai_provider import (
        LLMProviderError,
    )

    with patch(
        "app.services.ai.providers.openai_provider.OpenAI"
    ) as mock_openai:
        mock_client = mock_openai.return_value

        mock_client.responses.create.side_effect = RuntimeError(
            "Connection failed"
        )

        provider = OpenAIProvider(
            api_key="test-api-key",
            model="test-model",
        )

        try:
            provider.generate("Test prompt")
        except LLMProviderError as exc:
            assert str(exc) == (
                "The LLM provider failed to generate a response."
            )
        else:
            raise AssertionError(
                "Expected LLMProviderError"
            )


def test_openai_provider_rejects_empty_response() -> None:
    from app.services.ai.providers.openai_provider import (
        LLMProviderError,
    )

    mock_response = Mock()
    mock_response.output_text = ""

    with patch(
        "app.services.ai.providers.openai_provider.OpenAI"
    ) as mock_openai:
        mock_client = mock_openai.return_value
        mock_client.responses.create.return_value = mock_response

        provider = OpenAIProvider(
            api_key="test-api-key",
            model="test-model",
        )

        try:
            provider.generate("Test prompt")
        except LLMProviderError as exc:
            assert str(exc) == (
                "The LLM provider returned an empty response."
            )
        else:
            raise AssertionError(
                "Expected LLMProviderError"
            )