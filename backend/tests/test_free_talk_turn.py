from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app
from app.services.stt.mock_provider import MOCK_TRANSCRIPT, MockSTTProvider
from app.services.stt.service import transcribe_audio

client = TestClient(app)


def test_mock_stt_provider_returns_fixed_transcript() -> None:
    provider = MockSTTProvider()

    transcript = provider.transcribe("ignored.m4a")

    assert transcript == MOCK_TRANSCRIPT


def test_transcribe_audio_uses_mock_provider_by_default() -> None:
    get_settings.cache_clear()

    with patch("app.services.stt.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(stt_provider="mock")
        transcript = transcribe_audio("sample.m4a")

    get_settings.cache_clear()
    assert transcript == MOCK_TRANSCRIPT


def test_free_talk_turn_endpoint_mock_stt_and_mock_llm() -> None:
    get_settings.cache_clear()

    with patch("app.services.stt.service.get_settings") as stt_settings_mock:
        with patch("app.services.llm.service.get_settings") as llm_settings_mock:
            stt_settings_mock.return_value = Settings(stt_provider="mock")
            llm_settings_mock.return_value = Settings(llm_provider="mock")
            response = client.post(
                "/free-talk/turn",
                data={"scenario": "daily_conversation"},
                files={"audio": ("test.m4a", b"fake-audio", "audio/mp4")},
            )

    get_settings.cache_clear()

    assert response.status_code == 200
    data = response.json()
    assert data["transcript"] == MOCK_TRANSCRIPT
    assert data["correction"] == "I want to practice English."
    assert data["scores"]["grammar"] == 7


def test_free_talk_turn_endpoint_requires_audio() -> None:
    response = client.post(
        "/free-talk/turn",
        data={"scenario": "daily_conversation"},
    )

    assert response.status_code == 422
