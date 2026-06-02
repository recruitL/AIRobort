import re
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app
from app.services.tts.mock_provider import PLACEHOLDER_MP3
from app.services.tts.storage import generate_audio_filename

client = TestClient(app)

AUDIO_FILENAME_PATTERN = re.compile(r"^tts_\d+_[0-9a-f]{8}\.mp3$")


def test_generate_audio_filename_format() -> None:
    filename = generate_audio_filename()

    assert AUDIO_FILENAME_PATTERN.match(filename)


def test_tts_speak_requires_non_blank_text() -> None:
    response = client.post("/tts/speak", json={"text": "   "})

    assert response.status_code == 422


def test_tts_speak_requires_text_field() -> None:
    response = client.post("/tts/speak", json={})

    assert response.status_code == 422


def test_tts_speak_mock_returns_audio_url() -> None:
    get_settings.cache_clear()

    with patch("app.services.tts.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(tts_provider="mock")
        response = client.post(
            "/tts/speak",
            json={"text": "Hello there.", "voice": "default"},
        )

    get_settings.cache_clear()

    assert response.status_code == 200
    data = response.json()
    assert data["audio_url"].startswith("/static/audio/tts_")
    assert data["audio_url"].endswith(".mp3")

    filename = Path(data["audio_url"]).name
    assert AUDIO_FILENAME_PATTERN.match(filename)

    generated_path = Path(__file__).resolve().parent.parent / data["audio_url"].lstrip("/")
    assert generated_path.is_file()
    assert generated_path.stat().st_size > 0
    generated_path.unlink(missing_ok=True)


def test_tts_speak_serves_generated_audio_file() -> None:
    get_settings.cache_clear()

    with patch("app.services.tts.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(tts_provider="mock")
        speak_response = client.post(
            "/tts/speak",
            json={"text": "Play this.", "voice": "default"},
        )

    get_settings.cache_clear()

    assert speak_response.status_code == 200
    audio_url = speak_response.json()["audio_url"]

    audio_response = client.get(audio_url)

    assert audio_response.status_code == 200
    assert audio_response.headers["content-type"].startswith("audio/")

    generated_path = Path(__file__).resolve().parent.parent / audio_url.lstrip("/")
    generated_path.unlink(missing_ok=True)


def test_tts_speak_returns_501_when_placeholder_missing() -> None:
    get_settings.cache_clear()

    with patch("app.services.tts.service.get_settings") as settings_mock:
        with patch("app.services.tts.mock_provider.PLACEHOLDER_MP3", Path("/missing/placeholder.mp3")):
            settings_mock.return_value = Settings(tts_provider="mock")
            response = client.post(
                "/tts/speak",
                json={"text": "Hello there."},
            )

    get_settings.cache_clear()

    assert response.status_code == 501
    assert "Mock TTS has no audio output" in response.json()["detail"]


def test_tts_speak_custom_http_provider_returns_501() -> None:
    get_settings.cache_clear()

    with patch("app.services.tts.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(
            tts_provider="custom_http",
            tts_base_url="https://example.com/tts",
        )
        response = client.post(
            "/tts/speak",
            json={"text": "Hello there."},
        )

    get_settings.cache_clear()

    assert response.status_code == 501
    assert "Custom HTTP TTS provider is not implemented yet" in response.json()["detail"]


def test_tts_speak_openai_compatible_provider_returns_501_when_configured() -> None:
    get_settings.cache_clear()

    with patch("app.services.tts.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(
            tts_provider="openai_compatible",
            tts_base_url="https://api.openai.com/v1",
            tts_api_key="test-key",
            tts_model="tts-1",
        )
        response = client.post(
            "/tts/speak",
            json={"text": "Hello there."},
        )

    get_settings.cache_clear()

    assert response.status_code == 501
    assert "OpenAI-compatible TTS provider is configured but not implemented yet" in response.json()["detail"]


def test_tts_speak_openai_compatible_provider_requires_configuration() -> None:
    get_settings.cache_clear()

    with patch("app.services.tts.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(
            tts_provider="openai_compatible",
            tts_base_url="",
            tts_api_key="",
            tts_model="",
            llm_base_url="",
            llm_api_key="",
            llm_model="",
        )
        response = client.post(
            "/tts/speak",
            json={"text": "Hello there."},
        )

    get_settings.cache_clear()

    assert response.status_code == 500
    assert "OpenAI-compatible TTS is not configured" in response.json()["detail"]


def test_tts_speak_rejects_unsupported_provider() -> None:
    get_settings.cache_clear()

    with patch("app.services.tts.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(tts_provider="unknown")
        response = client.post(
            "/tts/speak",
            json={"text": "Hello there."},
        )

    get_settings.cache_clear()

    assert response.status_code == 500
    assert "Unsupported TTS provider" in response.json()["detail"]


def test_placeholder_mp3_is_bundled() -> None:
    assert PLACEHOLDER_MP3.is_file()
    assert PLACEHOLDER_MP3.stat().st_size > 0


def test_settings_empty_tts_provider_defaults_to_mock() -> None:
    settings = Settings(tts_provider="")

    assert settings.tts_provider == "mock"
