from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class FreeTalkLLMResult:
    ai_reply: str
    correction: str
    natural_version: str
    explanation_cn: str
    grammar: int
    naturalness: int


class LLMProvider(ABC):
    @abstractmethod
    def generate(self, text: str, scenario: str) -> FreeTalkLLMResult:
        raise NotImplementedError
