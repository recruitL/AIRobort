from pathlib import Path
from unittest.mock import MagicMock, patch

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app
from app.services.stt.base import STTConfigurationError, STTEmptyTranscriptError, STTTranscriptionError
from app.services.stt.mock_provider import MOCK_TRANSCRIPT, MockSTTProvider
from app.services.stt.openai_compatible_provider import (
    OpenAICompatibleSTTProvider,
    guess_audio_content_type,
    resolve_audio_transcriptions_url,
)
from app.services.stt.service import _build_provider, transcribe_audio

client = TestClient(app)


@pytest.mark.parametrize(
    ("base_url", "expected"),
    [
        ("https://api.openai.com/v1", "https://api.openai.com/v1/audio/transcriptions"),
        (
            "https://api.openai.com/v1/audio/transcriptions",
            "https://api.openai.com/v1/audio/transcriptions",
        ),
        ("https://api.example.com", "https://api.example.com/v1/audio/transcriptions"),
    ],
)
def test_resolve_audio_transcriptions_url(base_url: str, expected: str) -> None:
    assert resolve_audio_transcriptions_url(base_url) == expected


def test_guess_audio_content_type_for_m4a() -> None:
    assert guess_audio_content_type(Path("sample.m4a")) == "audio/mp4"


def test_build_provider_selects_mock() -> None:
    with patch("app.services.stt.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(stt_provider="mock")
        provider = _build_provider()

    assert isinstance(provider, MockSTTProvider)


def test_build_provider_selects_openai_compatible() -> None:
    with patch("app.services.stt.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(
            stt_provider="openai_compatible",
            stt_base_url="https://api.openai.com/v1",
            stt_api_key="test-key",
            stt_model="whisper-1",
        )
        provider = _build_provider()

    assert isinstance(provider, OpenAICompatibleSTTProvider)
    assert provider.transcriptions_url == "https://api.openai.com/v1/audio/transcriptions"


def test_build_provider_openai_compatible_requires_configuration() -> None:
    with patch("app.services.stt.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(
            stt_provider="openai_compatible",
            stt_base_url="",
            stt_api_key="",
            stt_model="",
            llm_base_url="",
            llm_api_key="",
            llm_model="",
        )
        with pytest.raises(STTConfigurationError, match="not configured"):
            _build_provider()


def test_openai_compatible_provider_calls_transcriptions_endpoint() -> None:
    provider = OpenAICompatibleSTTProvider(
        base_url="https://api.openai.com/v1",
        api_key="test-key",
        model="whisper-1",
    )

    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {"text": "Hello from Whisper."}

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.post.return_value = mock_response

    audio_path = Path(__file__).resolve().parent / "fixtures" / "sample.m4a"
    audio_path.parent.mkdir(parents=True, exist_ok=True)
    audio_path.write_bytes(b"fake-m4a-audio")

    try:
        with patch(
            "app.services.stt.openai_compatible_provider.httpx.Client",
            return_value=mock_client,
        ):
            transcript = provider.transcribe(str(audio_path))
    finally:
        audio_path.unlink(missing_ok=True)

    call_kwargs = mock_client.post.call_args.kwargs
    assert call_kwargs["headers"]["Authorization"] == "Bearer test-key"
    assert call_kwargs["data"]["model"] == "whisper-1"
    assert call_kwargs["files"]["file"][0] == "sample.m4a"
    assert call_kwargs["files"]["file"][2] == "audio/mp4"
    assert mock_client.post.call_args.args[0] == "https://api.openai.com/v1/audio/transcriptions"
    assert transcript == "Hello from Whisper."


def test_openai_compatible_provider_http_error_is_sanitized() -> None:
    provider = OpenAICompatibleSTTProvider(
        base_url="https://api.openai.com/v1",
        api_key="test-key",
        model="whisper-1",
    )

    request = httpx.Request("POST", "https://api.openai.com/v1/audio/transcriptions")
    response = httpx.Response(401, request=request, text='{"error":"invalid key"}')
    http_error = httpx.HTTPStatusError("Unauthorized", request=request, response=response)

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.post.side_effect = http_error

    audio_path = Path(__file__).resolve().parent / "fixtures" / "sample.m4a"
    audio_path.parent.mkdir(parents=True, exist_ok=True)
    audio_path.write_bytes(b"fake-m4a-audio")

    try:
        with patch(
            "app.services.stt.openai_compatible_provider.httpx.Client",
            return_value=mock_client,
        ):
            with pytest.raises(STTTranscriptionError, match="HTTP 401"):
                provider.transcribe(str(audio_path))
    finally:
        audio_path.unlink(missing_ok=True)


def test_openai_compatible_provider_empty_transcript_returns_400_via_endpoint() -> None:
    get_settings.cache_clear()

    mock_response = MagicMock()
    mock_response.raise_for_status.return_value = None
    mock_response.json.return_value = {"text": "   "}

    mock_client = MagicMock()
    mock_client.__enter__.return_value = mock_client
    mock_client.post.return_value = mock_response

    with patch("app.services.stt.service.get_settings") as stt_settings_mock:
        with patch("app.services.llm.service.get_settings") as llm_settings_mock:
            with patch(
                "app.services.stt.openai_compatible_provider.httpx.Client",
                return_value=mock_client,
            ):
                stt_settings_mock.return_value = Settings(
                    stt_provider="openai_compatible",
                    stt_base_url="https://api.openai.com/v1",
                    stt_api_key="test-key",
                    stt_model="whisper-1",
                )
                llm_settings_mock.return_value = Settings(llm_provider="mock")
                response = client.post(
                    "/free-talk/turn",
                    data={"scenario": "daily_conversation"},
                    files={"audio": ("test.m4a", b"fake-audio", "audio/mp4")},
                )

    get_settings.cache_clear()

    assert response.status_code == 400
    assert response.json()["detail"] == "STT returned an empty transcript."


def test_transcribe_audio_uses_mock_provider_by_default() -> None:
    get_settings.cache_clear()

    with patch("app.services.stt.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(stt_provider="mock")
        transcript = transcribe_audio("sample.m4a")

    get_settings.cache_clear()
    assert transcript == MOCK_TRANSCRIPT
