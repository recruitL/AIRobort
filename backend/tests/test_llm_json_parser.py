import json

import pytest

from app.services.llm.json_parser import extract_json_text, parse_free_talk_json
from app.services.llm.openai_compatible_provider import resolve_chat_completions_url


def test_resolve_chat_completions_url_with_v1_suffix() -> None:
    assert (
        resolve_chat_completions_url("https://api.openai.com/v1")
        == "https://api.openai.com/v1/chat/completions"
    )


def test_resolve_chat_completions_url_without_v1_suffix() -> None:
    assert (
        resolve_chat_completions_url("https://api.deepseek.com")
        == "https://api.deepseek.com/v1/chat/completions"
    )


def test_extract_json_text_from_raw_json() -> None:
    raw = '{"ai_reply":"Hi","correction":"Hi","natural_version":"Hi","explanation_cn":"好","grammar_score":8,"naturalness_score":7}'
    assert extract_json_text(raw) == raw


def test_extract_json_text_from_json_code_fence() -> None:
    raw = """```json
{
  "ai_reply": "Hi"
}
```"""
    assert extract_json_text(raw).startswith("{")


def test_extract_json_text_from_plain_code_fence() -> None:
    raw = """```
{"ai_reply":"Hi","correction":"Hi","natural_version":"Hi","explanation_cn":"好","grammar_score":8,"naturalness_score":7}
```"""
    extracted = extract_json_text(raw)
    assert json.loads(extracted)["ai_reply"] == "Hi"


def test_extract_json_text_from_wrapped_prose() -> None:
    raw = 'Here is the result:\n{"ai_reply":"Hi","correction":"Hi","natural_version":"Hi","explanation_cn":"好","grammar_score":8,"naturalness_score":7}\nThanks.'
    extracted = extract_json_text(raw)
    assert json.loads(extracted)["grammar_score"] == 8


def test_parse_free_talk_json_success() -> None:
    content = json.dumps(
        {
            "ai_reply": "Sure.",
            "correction": "I want to practice English.",
            "natural_version": "I want to improve my spoken English.",
            "explanation_cn": "practice 前面需要加 to。",
            "grammar_score": 7,
            "naturalness_score": 6,
        }
    )

    result = parse_free_talk_json(content)

    assert result.ai_reply == "Sure."
    assert result.grammar == 7
    assert result.naturalness == 6


def test_parse_free_talk_json_invalid_json_raises() -> None:
    with pytest.raises(ValueError, match="invalid JSON"):
        parse_free_talk_json("{not json")


def test_parse_free_talk_json_missing_fields_raises() -> None:
    with pytest.raises(ValueError, match="missing fields"):
        parse_free_talk_json('{"ai_reply":"Hi"}')
