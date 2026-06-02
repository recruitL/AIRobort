from pathlib import Path

from app.services.tts.base import TTSSynthesisError
from app.services.tts.providers import TTSProvider


class CustomHttpTTSProvider(TTSProvider):
    def __init__(self, base_url: str = "") -> None:
        self.base_url = base_url.rstrip("/")

    def synthesize(self, text: str, voice: str, output_path: Path) -> None:
        del text, voice, output_path
        raise TTSSynthesisError(
            "Custom HTTP TTS provider is not implemented yet. "
            "Use TTS_PROVIDER=mock for local development."
        )
