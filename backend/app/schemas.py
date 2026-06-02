from typing import Literal

from pydantic import BaseModel, Field, field_validator


class ScriptTurn(BaseModel):
    index: int
    role: str
    line: str


class ParsedScript(BaseModel):
    roles: list[str]
    turns: list[ScriptTurn]


class ParseScriptRequest(BaseModel):
    raw_text: str = Field(min_length=1)


class ParseScriptResponse(ParsedScript):
    pass


class StartSessionRequest(BaseModel):
    script: ParsedScript
    user_role: str = Field(min_length=1)


class SessionTurnState(BaseModel):
    current_turn_index: int
    next_action: Literal["ai_speak", "user_speak"] | None = None
    line: str | None = None
    reference_text: str | None = None
    finished: bool


class StartSessionResponse(SessionTurnState):
    session_id: str


class AdvanceSessionResponse(SessionTurnState):
    pass


class PronunciationScores(BaseModel):
    pronunciation: float
    accuracy: float
    fluency: float
    completeness: float
    prosody: float | None = None


class WordFeedback(BaseModel):
    word: str
    accuracy: float
    error_type: str = "None"


class PronunciationScoreResponse(BaseModel):
    reference_text: str
    recognized_text: str
    scores: PronunciationScores
    words: list[WordFeedback] = Field(default_factory=list)


class FreeTalkTextRequest(BaseModel):
    text: str = Field(min_length=1)
    scenario: str = "daily_conversation"

    @field_validator("text")
    @classmethod
    def validate_text_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("text must not be empty.")
        return cleaned


class FreeTalkScores(BaseModel):
    grammar: int
    naturalness: int


class FreeTalkTextResponse(BaseModel):
    transcript: str
    ai_reply: str
    correction: str
    natural_version: str
    explanation_cn: str
    scores: FreeTalkScores


class TtsRequest(BaseModel):
    text: str = Field(min_length=1)
    voice: str = "default"

    @field_validator("text")
    @classmethod
    def validate_text_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("text must not be empty.")
        return cleaned


class TtsResponse(BaseModel):
    audio_url: str
