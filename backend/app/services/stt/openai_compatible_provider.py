from pathlib import Path

import httpx

from app.services.stt.base import (
    STTConfigurationError,
    STTEmptyTranscriptError,
    STTTranscriptionError,
)
from app.services.stt.providers import STTProvider

# TODO: Optional ffmpeg conversion to wav/mp3 if a provider rejects m4a uploads.


def resolve_audio_transcriptions_url(base_url: str) -> str:
    base = base_url.rstrip("/")
    if base.endswith("/audio/transcriptions"):
        return base
    if base.endswith("/v1"):
        return f"{base}/audio/transcriptions"
    return f"{base}/v1/audio/transcriptions"


def guess_audio_content_type(audio_path: Path) -> str:
    suffix = audio_path.suffix.lower()
    if suffix in {".m4a", ".mp4"}:
        return "audio/mp4"
    if suffix == ".mp3":
        return "audio/mpeg"
    if suffix == ".wav":
        return "audio/wav"
    if suffix in {".webm", ".ogg"}:
        return f"audio/{suffix.lstrip('.')}"
    return "application/octet-stream"


class OpenAICompatibleSTTProvider(STTProvider):
    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        if not base_url or not api_key or not model:
            raise STTConfigurationError(
                "OpenAI-compatible STT is not configured. "
                "Set STT_BASE_URL, STT_API_KEY, and STT_MODEL."
            )
        self.transcriptions_url = resolve_audio_transcriptions_url(base_url)
        self.api_key = api_key
        self.model = model

    def transcribe(self, audio_path: str) -> str:
        audio_file = Path(audio_path)
        if not audio_file.exists():
            raise STTTranscriptionError("Audio file for transcription was not found.")

        headers = {"Authorization": f"Bearer {self.api_key}"}
        content_type = guess_audio_content_type(audio_file)

        try:
            with httpx.Client(timeout=120.0) as client:
                with audio_file.open("rb") as file_handle:
                    response = client.post(
                        self.transcriptions_url,
                        headers=headers,
                        data={"model": self.model},
                        files={
                            "file": (
                                audio_file.name,
                                file_handle,
                                content_type,
                            )
                        },
                    )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise STTTranscriptionError(
                f"STT request failed with HTTP {exc.response.status_code}"
            ) from exc
        except httpx.HTTPError as exc:
            raise STTTranscriptionError("STT request failed due to a network error.") from exc

        try:
            payload = response.json()
        except ValueError as exc:
            raise STTTranscriptionError("STT response was not valid JSON.") from exc

        text = payload.get("text") if isinstance(payload, dict) else None
        if not isinstance(text, str):
            raise STTTranscriptionError("STT response missing transcript text.")

        cleaned = text.strip()
        if not cleaned:
            raise STTEmptyTranscriptError("STT returned an empty transcript.")

        return cleaned
