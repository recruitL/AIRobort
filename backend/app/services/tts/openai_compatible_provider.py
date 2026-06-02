from pathlib import Path

from app.services.tts.base import TTSConfigurationError, TTSSynthesisError
from app.services.tts.providers import TTSProvider


def resolve_speech_url(base_url: str) -> str:
    base = base_url.rstrip("/")
    if base.endswith("/audio/speech"):
        return base
    if base.endswith("/v1"):
        return f"{base}/audio/speech"
    return f"{base}/v1/audio/speech"


class OpenAICompatibleTTSProvider(TTSProvider):
    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        if not base_url or not api_key or not model:
            raise TTSConfigurationError(
                "OpenAI-compatible TTS is not configured. "
                "Set TTS_BASE_URL, TTS_API_KEY, and TTS_MODEL."
            )
        self.speech_url = resolve_speech_url(base_url)
        self.api_key = api_key
        self.model = model

    def synthesize(self, text: str, voice: str, output_path: Path) -> None:
        del text, voice, output_path
        raise TTSSynthesisError(
            "OpenAI-compatible TTS provider is configured but not implemented yet."
        )
