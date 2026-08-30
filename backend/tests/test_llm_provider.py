import pytest

from app.services.ai.providers.base import LLMProvider


def test_llm_provider_is_abstract() -> None:
    with pytest.raises(TypeError):
        LLMProvider()