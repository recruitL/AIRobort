from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app
from app.services.llm.mock_provider import MockLLMProvider
from app.services.llm.service import generate_free_talk_response

client = TestClient(app)


def test_mock_provider_returns_deterministic_response() -> None:
    provider = MockLLMProvider()

    result = provider.generate("I want practice English.", "daily_conversation")

    assert "practice" in result.ai_reply.lower()
    assert result.correction == "I want to practice English."
    assert result.explanation_cn == "practice 前面需要加 to。"
    assert result.grammar == 7
    assert result.naturalness == 6


def test_generate_free_talk_response_with_mock_provider() -> None:
    get_settings.cache_clear()

    with patch("app.services.llm.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(llm_provider="mock")
        result = generate_free_talk_response(
            "I want practice English.",
            "daily_conversation",
        )

    get_settings.cache_clear()

    assert result["transcript"] == "I want practice English."
    assert result["correction"] == "I want to practice English."
    assert result["scores"]["grammar"] == 7
    assert result["scores"]["naturalness"] == 6


def test_free_talk_text_endpoint_success() -> None:
    get_settings.cache_clear()

    with patch("app.services.llm.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(llm_provider="mock")
        response = client.post(
            "/free-talk/text",
            json={
                "text": "I want practice English.",
                "scenario": "daily_conversation",
            },
        )

    get_settings.cache_clear()

    assert response.status_code == 200
    data = response.json()
    assert data["transcript"] == "I want practice English."
    assert data["correction"] == "I want to practice English."
    assert data["scores"]["grammar"] == 7


def test_free_talk_text_endpoint_rejects_empty_text() -> None:
    response = client.post(
        "/free-talk/text",
        json={"text": "   ", "scenario": "daily_conversation"},
    )

    assert response.status_code == 422


def test_free_talk_text_endpoint_invalid_llm_json_returns_502() -> None:
    get_settings.cache_clear()

    class BrokenProvider:
        def generate(self, text: str, scenario: str):
            raise ValueError("LLM returned invalid JSON.")

    with patch("app.services.llm.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(llm_provider="mock")
        with patch("app.services.llm.service._build_provider", return_value=BrokenProvider()):
            response = client.post(
                "/free-talk/text",
                json={"text": "Hello", "scenario": "daily_conversation"},
            )

    get_settings.cache_clear()
    assert response.status_code == 502
    assert "invalid JSON" in response.json()["detail"]
