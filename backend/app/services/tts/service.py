from pathlib import Path

from app.config import get_settings
from app.services.tts.base import TTSConfigurationError
from app.services.tts.custom_http_provider import CustomHttpTTSProvider
from app.services.tts.mock_provider import MockTTSProvider
from app.services.tts.openai_compatible_provider import OpenAICompatibleTTSProvider
from app.services.tts.providers import TTSProvider
from app.services.tts.storage import generate_audio_filename

BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent.parent
STATIC_AUDIO_DIR = BACKEND_ROOT / "static" / "audio"


def _build_provider() -> TTSProvider:
    settings = get_settings()
    provider = settings.tts_provider.lower()

    if provider == "mock":
        return MockTTSProvider()

    if provider == "openai_compatible":
        base_url = settings.tts_base_url or settings.llm_base_url
        api_key = settings.tts_api_key or settings.llm_api_key
        model = settings.tts_model or "tts-1"
        return OpenAICompatibleTTSProvider(
            base_url=base_url,
            api_key=api_key,
            model=model,
        )

    if provider == "custom_http":
        return CustomHttpTTSProvider(base_url=settings.tts_base_url)

    raise TTSConfigurationError(
        f"Unsupported TTS provider '{settings.tts_provider}'. "
        "Use 'mock', 'openai_compatible', or 'custom_http'."
    )


def synthesize_speech(text: str, voice: str | None = None) -> str:
    settings = get_settings()
    cleaned_voice = (voice or settings.tts_voice or "default").strip() or "default"
    provider = _build_provider()

    filename = generate_audio_filename()
    output_path = STATIC_AUDIO_DIR / filename
    provider.synthesize(text, cleaned_voice, output_path)

    return f"/static/audio/{filename}"
