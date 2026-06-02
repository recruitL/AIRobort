from app.config import get_settings
from app.services.pronunciation.azure_provider import AzurePronunciationProvider
from app.services.pronunciation.base import PronunciationConfigurationError
from app.services.pronunciation.mock_provider import MockPronunciationProvider
from app.services.pronunciation.providers import PronunciationProvider


def _build_provider() -> PronunciationProvider:
    settings = get_settings()
    provider = settings.pronunciation_provider.lower()

    if provider == "mock":
        return MockPronunciationProvider()

    if provider == "azure":
        return AzurePronunciationProvider()

    raise PronunciationConfigurationError(
        f"Unsupported pronunciation provider '{settings.pronunciation_provider}'. "
        "Use 'mock' or 'azure'."
    )


def score_pronunciation(audio_path: str, reference_text: str) -> dict:
    provider = _build_provider()
    return provider.score(audio_path, reference_text)
