import httpx

from app.config import get_settings
from app.services.llm.base import FreeTalkLLMResult, LLMProvider
from app.services.llm.mock_provider import MockLLMProvider
from app.services.llm.openai_compatible_provider import OpenAICompatibleLLMProvider


class FreeTalkServiceError(Exception):
    pass


class LLMConfigurationError(FreeTalkServiceError):
    pass


class LLMResponseError(FreeTalkServiceError):
    pass


def _build_provider() -> LLMProvider:
    settings = get_settings()
    provider = settings.llm_provider.lower()

    if provider == "mock":
        return MockLLMProvider()

    if provider == "openai_compatible":
        if not settings.llm_base_url or not settings.llm_api_key or not settings.llm_model:
            raise LLMConfigurationError(
                "OpenAI-compatible LLM is not configured. "
                "Set LLM_BASE_URL, LLM_API_KEY, and LLM_MODEL in .env."
            )
        return OpenAICompatibleLLMProvider(
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key,
            model=settings.llm_model,
        )

    raise LLMConfigurationError(
        f"Unsupported LLM provider '{settings.llm_provider}'. "
        "Use 'mock' or 'openai_compatible'."
    )


def generate_free_talk_response(text: str, scenario: str) -> dict:
    provider = _build_provider()

    try:
        result: FreeTalkLLMResult = provider.generate(text, scenario)
    except ValueError as exc:
        raise LLMResponseError(str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        raise FreeTalkServiceError(str(exc)) from exc
    except httpx.HTTPError as exc:
        raise FreeTalkServiceError("LLM request failed due to a network error.") from exc

    return {
        "transcript": text,
        "ai_reply": result.ai_reply,
        "correction": result.correction,
        "natural_version": result.natural_version,
        "explanation_cn": result.explanation_cn,
        "scores": {
            "grammar": result.grammar,
            "naturalness": result.naturalness,
        },
    }
