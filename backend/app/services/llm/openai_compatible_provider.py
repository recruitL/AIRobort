import httpx

from app.services.llm.base import FreeTalkLLMResult, LLMProvider
from app.services.llm.json_parser import parse_free_talk_json

SYSTEM_PROMPT = """You are an English speaking coach for Chinese native speakers.
Return JSON only with this exact schema:
{
  "ai_reply": "English reply to continue the conversation",
  "correction": "corrected version of the user's sentence",
  "natural_version": "more natural English version",
  "explanation_cn": "Chinese explanation of the correction",
  "grammar_score": 0,
  "naturalness_score": 0
}
Rules:
- ai_reply must be in English.
- explanation_cn must be in Chinese.
- grammar_score and naturalness_score are integers from 0 to 10.
- Do not include markdown or extra text outside the JSON object."""


def resolve_chat_completions_url(base_url: str) -> str:
    base = base_url.rstrip("/")
    if base.endswith("/chat/completions"):
        return base
    if base.endswith("/v1"):
        return f"{base}/chat/completions"
    return f"{base}/v1/chat/completions"


class OpenAICompatibleLLMProvider(LLMProvider):
    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        self.chat_completions_url = resolve_chat_completions_url(base_url)
        self.api_key = api_key
        self.model = model

    def generate(self, text: str, scenario: str) -> FreeTalkLLMResult:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Scenario: {scenario}\n"
                        f"User text: {text}\n"
                        "Respond with JSON only."
                    ),
                },
            ],
            "temperature": 0.4,
            "response_format": {"type": "json_object"},
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            with httpx.Client(timeout=60.0) as client:
                response = client.post(
                    self.chat_completions_url,
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise httpx.HTTPStatusError(
                f"LLM request failed with HTTP {exc.response.status_code}",
                request=exc.request,
                response=exc.response,
            ) from exc

        data = response.json()
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ValueError("LLM response missing message content.") from exc

        if not isinstance(content, str) or not content.strip():
            raise ValueError("LLM returned empty content.")

        return parse_free_talk_json(content)
