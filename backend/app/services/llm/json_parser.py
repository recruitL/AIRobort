import json
import re

from app.services.llm.base import FreeTalkLLMResult

_JSON_FENCE_PATTERN = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL | re.IGNORECASE)


def extract_json_text(content: str) -> str:
    cleaned = content.strip()
    if not cleaned:
        raise ValueError("LLM returned empty content.")

    fence_match = _JSON_FENCE_PATTERN.search(cleaned)
    if fence_match:
        return fence_match.group(1).strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.removeprefix("```json").removeprefix("```")
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return cleaned[start : end + 1]

    return cleaned


def parse_free_talk_json(content: str) -> FreeTalkLLMResult:
    json_text = extract_json_text(content)

    try:
        payload = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise ValueError("LLM returned invalid JSON.") from exc

    if not isinstance(payload, dict):
        raise ValueError("LLM JSON must be an object.")

    required_fields = [
        "ai_reply",
        "correction",
        "natural_version",
        "explanation_cn",
        "grammar_score",
        "naturalness_score",
    ]
    missing = [field for field in required_fields if field not in payload]
    if missing:
        raise ValueError(f"LLM JSON missing fields: {', '.join(missing)}")

    return FreeTalkLLMResult(
        ai_reply=str(payload["ai_reply"]),
        correction=str(payload["correction"]),
        natural_version=str(payload["natural_version"]),
        explanation_cn=str(payload["explanation_cn"]),
        grammar=int(payload["grammar_score"]),
        naturalness=int(payload["naturalness_score"]),
    )
