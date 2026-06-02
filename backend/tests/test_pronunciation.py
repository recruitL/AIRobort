import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import azure.cognitiveservices.speech as speechsdk
import pytest
from fastapi.testclient import TestClient

from app.config import Settings, get_settings
from app.main import app
from app.services.pronunciation import (
    FFmpegConversionError,
    FFmpegNotFoundError,
    convert_to_wav,
    prepare_audio_for_assessment,
    score_pronunciation,
)
from app.services.pronunciation.mock_provider import MockPronunciationProvider

client = TestClient(app)


def test_convert_to_wav_raises_when_ffmpeg_missing() -> None:
    with patch("app.services.pronunciation.audio.shutil.which", return_value=None):
        with pytest.raises(FFmpegNotFoundError):
            convert_to_wav("input.m4a", "output.wav")


def test_convert_to_wav_raises_on_ffmpeg_failure() -> None:
    with patch("app.services.pronunciation.audio.shutil.which", return_value="/usr/bin/ffmpeg"):
        with patch(
            "app.services.pronunciation.audio.subprocess.run",
            return_value=type("Result", (), {"returncode": 1, "stderr": "bad input"})(),
        ):
            with pytest.raises(FFmpegConversionError, match="bad input"):
                convert_to_wav("input.m4a", "output.wav")


def test_prepare_audio_for_assessment_converts_m4a(tmp_path: Path) -> None:
    source = tmp_path / "sample.m4a"
    source.write_bytes(b"fake")

    with patch("app.services.pronunciation.audio.convert_to_wav") as convert_mock:
        assessment_path, converted = prepare_audio_for_assessment(source)

    convert_mock.assert_called_once_with(str(source), str(source.with_suffix(".wav")))
    assert converted is True
    assert assessment_path == source.with_suffix(".wav")


def test_prepare_audio_for_assessment_keeps_wav(tmp_path: Path) -> None:
    source = tmp_path / "sample.wav"
    source.write_bytes(b"fake")

    assessment_path, converted = prepare_audio_for_assessment(source)

    assert converted is False
    assert assessment_path == source


def test_mock_provider_returns_deterministic_scores() -> None:
    provider = MockPronunciationProvider()
    reference_text = "I'd like to make a reservation."

    result = provider.score("ignored.m4a", reference_text)

    assert result["reference_text"] == reference_text
    assert result["recognized_text"] == reference_text
    assert result["scores"]["pronunciation"] == 85.0
    assert result["scores"]["accuracy"] == 86.0
    assert result["scores"]["fluency"] == 80.0
    assert result["scores"]["completeness"] == 90.0
    assert result["scores"]["prosody"] is None
    assert len(result["words"]) == 6
    assert result["words"][0] == {
        "word": "I'd",
        "accuracy": 85.0,
        "error_type": "None",
    }


def test_score_pronunciation_uses_mock_provider_by_default() -> None:
    get_settings.cache_clear()

    with patch("app.services.pronunciation.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(pronunciation_provider="mock")
        result = score_pronunciation("sample.m4a", "Hello world.")

    get_settings.cache_clear()

    assert result["recognized_text"] == "Hello world."
    assert result["scores"]["pronunciation"] == 85.0
    assert len(result["words"]) == 2


def test_score_endpoint_mock_provider_success() -> None:
    get_settings.cache_clear()

    with patch("app.services.pronunciation.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(pronunciation_provider="mock")
        response = client.post(
            "/pronunciation/score",
            data={"reference_text": "Hello world."},
            files={"audio": ("test.m4a", b"abc", "audio/mp4")},
        )

    get_settings.cache_clear()

    assert response.status_code == 200
    data = response.json()
    assert data["recognized_text"] == "Hello world."
    assert data["scores"]["pronunciation"] == 85.0
    assert data["words"][0]["word"] == "Hello"


def test_score_endpoint_requires_reference_text() -> None:
    response = client.post(
        "/pronunciation/score",
        data={"reference_text": "   "},
        files={"audio": ("test.m4a", b"abc", "audio/mp4")},
    )

    assert response.status_code == 400
    assert "reference_text" in response.json()["detail"]


def test_score_endpoint_requires_azure_credentials_when_provider_is_azure() -> None:
    get_settings.cache_clear()
    settings = Settings(
        pronunciation_provider="azure",
        azure_speech_key="",
        azure_speech_region="",
    )

    with patch("app.services.pronunciation.service.get_settings", return_value=settings):
        with patch("app.services.pronunciation.azure_provider.get_settings", return_value=settings):
            response = client.post(
                "/pronunciation/score",
                data={"reference_text": "Hello world."},
                files={"audio": ("test.wav", b"abc", "audio/wav")},
            )

    get_settings.cache_clear()
    assert response.status_code == 500
    assert "AZURE_SPEECH_KEY" in response.json()["detail"]


def test_score_pronunciation_azure_returns_expected_shape() -> None:
    payload = {
        "NBest": [
            {
                "Words": [
                    {
                        "Word": "hello",
                        "PronunciationAssessment": {
                            "AccuracyScore": 90,
                            "ErrorType": "None",
                        },
                    }
                ],
                "PronunciationAssessment": {"ProsodyScore": 80},
            }
        ]
    }
    fake_result = MagicMock()
    fake_result.text = "Hello world."
    fake_result.properties = {
        speechsdk.PropertyId.SpeechServiceResponse_JsonResult: json.dumps(payload)
    }

    fake_assessment = MagicMock()
    fake_assessment.pronunciation_score = 85.0
    fake_assessment.accuracy_score = 86.0
    fake_assessment.fluency_score = 80.0
    fake_assessment.completeness_score = 90.0

    with patch("app.services.pronunciation.service.get_settings") as settings_mock:
        settings_mock.return_value = Settings(pronunciation_provider="azure")
        with patch(
            "app.services.pronunciation.azure_provider._ensure_azure_credentials",
            return_value=("key", "region"),
        ):
            with patch(
                "app.services.pronunciation.azure_provider._run_azure_assessment",
                return_value=(fake_result, fake_assessment),
            ):
                result = score_pronunciation("sample.wav", "Hello world.")

    assert result["reference_text"] == "Hello world."
    assert result["recognized_text"] == "Hello world."
    assert result["scores"]["pronunciation"] == 85.0
    assert result["words"][0]["word"] == "hello"
    assert result["scores"]["prosody"] == 80.0
