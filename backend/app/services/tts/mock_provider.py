from pathlib import Path

from app.services.tts.base import TTSSynthesisError
from app.services.tts.providers import TTSProvider
from app.services.tts.storage import write_file_atomically

PLACEHOLDER_MP3 = (
    Path(__file__).resolve().parent.parent.parent.parent / "static" / "assets" / "placeholder.mp3"
)


class MockTTSProvider(TTSProvider):
    def synthesize(self, text: str, voice: str, output_path: Path) -> None:
        del text, voice

        if not PLACEHOLDER_MP3.is_file():
            raise TTSSynthesisError(
                "Mock TTS has no audio output: bundled placeholder.mp3 is missing."
            )

        write_file_atomically(PLACEHOLDER_MP3, output_path)
