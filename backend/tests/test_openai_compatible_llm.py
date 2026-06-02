from unittest.mock import MagicMock, patch

import httpx
import pytest

from app.config import Settings, get_settings
from app.services.llm.openai_compatible_provider import OpenAICompatibleLLMProvider
from app.services.llm.service import FreeTalkServiceError, generate_free_talk_response

VALID_LLM_JSON = """
{
  "ai_reply": "Sure. What topic would you like to practice?",
  "correction": "I want to practice English.",
  "natural_version": "I want to improve my spoken English.",
  "explanation_cn": "practice 前面需要加 to。",
  "grammar_score": 7,
  "naturalness_score": 6
}
"""


def test_openai_compatible_provider_calls_chat_completions() -> None:
    provider = OpenAICompatibleLLMProvider(
        base_url="https://api.deepseek.com",
        api_key="test-key",
        model="deepseek-chat",
    )

    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "choices": [{"message": {"content": VALID_LLM_JSON}}]
    }

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.post.return_value = mock_response

    with patch("app.services.llm.openai_compatible_provider.httpx.Client", return_value=mock_client):
        result = provider.generate("I want practice English.", "daily_conversation")

    call_kwargs = mock_client.post.call_args.kwargs
    assert call_kwargs["json"]["model"] == "deepseek-chat"
    assert call_kwargs["json"]["response_format"] == {"type": "json_object"}
    assert call_kwargs["headers"]["Authorization"] == "Bearer test-key"
    assert provider.chat_completions_url == "https://api.deepseek.com/v1/chat/completions"
    assert result.correction == "I want to practice English."
    assert result.grammar == 7


def test_openai_compatible_invalid_json_returns_controlled_error() -> None:
    provider = OpenAICompatibleLLMProvider(
        base_url="https://api.example.com/v1",
        api_key="test-key",
        model="demo-model",
    )

    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "not json"}}]
    }

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.post.return_value = mock_response

    with patch("app.services.llm.openai_compatible_provider.httpx.Client", return_value=mock_client):
        with pytest.raises(ValueError, match="invalid JSON"):
            provider.generate("Hello", "daily_conversation")


def test_generate_free_talk_openai_compatible_end_to_end() -> None:
    get_settings.cache_clear()

    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {
        "choices": [{"message": {"content": VALID_LLM_JSON}}]
    }

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.post.return_value = mock_response

    with patch("app.services.llm.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(
            llm_provider="openai_compatible",
            llm_base_url="https://api.example.com/v1",
            llm_api_key="test-key",
            llm_model="demo-model",
        )
        with patch("app.services.llm.openai_compatible_provider.httpx.Client", return_value=mock_client):
            result = generate_free_talk_response(
                "I want practice English.",
                "daily_conversation",
            )

    get_settings.cache_clear()

    assert result["transcript"] == "I want practice English."
    assert result["correction"] == "I want to practice English."
    assert result["scores"]["grammar"] == 7


def test_openai_compatible_http_error_does_not_include_api_key() -> None:
    get_settings.cache_clear()

    provider = OpenAICompatibleLLMProvider(
        base_url="https://api.example.com/v1",
        api_key="super-secret-key",
        model="demo-model",
    )

    request = httpx.Request("POST", "https://api.example.com/v1/chat/completions")
    response = httpx.Response(status_code=401, request=request)
    http_error = httpx.HTTPStatusError("Unauthorized", request=request, response=response)

    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = http_error

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.post.return_value = mock_response

    with patch("app.services.llm.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(
            llm_provider="openai_compatible",
            llm_base_url="https://api.example.com/v1",
            llm_api_key="super-secret-key",
            llm_model="demo-model",
        )
        with patch("app.services.llm.openai_compatible_provider.httpx.Client", return_value=mock_client):
            with patch("app.services.llm.service._build_provider", return_value=provider):
                with pytest.raises(FreeTalkServiceError) as exc_info:
                    generate_free_talk_response("Hello", "daily_conversation")

    get_settings.cache_clear()

    assert "super-secret-key" not in str(exc_info.value)
    assert "401" in str(exc_info.value)
