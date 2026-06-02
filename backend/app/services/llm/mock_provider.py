from app.services.llm.base import FreeTalkLLMResult, LLMProvider


class MockLLMProvider(LLMProvider):
    def generate(self, text: str, scenario: str) -> FreeTalkLLMResult:
        normalized = text.strip()
        correction = normalized
        explanation_cn = "Mock 模式：未调用真实 LLM。"

        if "practice english" in normalized.lower():
            correction = "I want to practice English."
            explanation_cn = "practice 前面需要加 to。"

        return FreeTalkLLMResult(
            ai_reply=(
                f"Sure. Let's practice {scenario.replace('_', ' ')}. "
                "What would you like to talk about?"
            ),
            correction=correction,
            natural_version="I want to improve my spoken English.",
            explanation_cn=explanation_cn,
            grammar=7,
            naturalness=6,
        )
