from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _default_provider(value: object, fallback: str) -> str:
    if value is None:
        return fallback
    if isinstance(value, str) and not value.strip():
        return fallback
    return str(value).strip()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI-ENRobort API"
    debug: bool = False
    pronunciation_provider: str = "mock"
    azure_speech_key: str = ""
    azure_speech_region: str = ""
    llm_provider: str = "mock"
    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model: str = ""
    stt_provider: str = "mock"
    stt_base_url: str = ""
    stt_api_key: str = ""
    stt_model: str = "whisper-1"
    tts_provider: str = "mock"
    tts_api_key: str = ""
    tts_base_url: str = ""
    tts_model: str = ""
    tts_voice: str = ""

    @field_validator(
        "pronunciation_provider",
        "llm_provider",
        "stt_provider",
        "tts_provider",
        mode="before",
    )
    @classmethod
    def default_empty_provider(cls, value: object, info) -> str:
        fallbacks = {
            "pronunciation_provider": "mock",
            "llm_provider": "mock",
            "stt_provider": "mock",
            "tts_provider": "mock",
        }
        return _default_provider(value, fallbacks[info.field_name])


@lru_cache
def get_settings() -> Settings:
    return Settings()
