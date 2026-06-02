from app.config import get_settings
from app.services.stt.base import STTConfigurationError
from app.services.stt.mock_provider import MockSTTProvider
from app.services.stt.openai_compatible_provider import OpenAICompatibleSTTProvider
from app.services.stt.providers import STTProvider


def _build_provider() -> STTProvider:
    settings = get_settings()
    provider = settings.stt_provider.lower()

    if provider == "mock":
        return MockSTTProvider()

    if provider == "openai_compatible":
        base_url = settings.stt_base_url or settings.llm_base_url
        api_key = settings.stt_api_key or settings.llm_api_key
        model = settings.stt_model or "whisper-1"
        return OpenAICompatibleSTTProvider(
            base_url=base_url,
            api_key=api_key,
            model=model,
        )

    raise STTConfigurationError(
        f"Unsupported STT provider '{settings.stt_provider}'. "
        "Use 'mock' or 'openai_compatible'."
    )


def transcribe_audio(audio_path: str) -> str:
    provider = _build_provider()
    return provider.transcribe(audio_path)
