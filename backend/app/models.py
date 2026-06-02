from dataclasses import dataclass

from app.schemas import ParsedScript


@dataclass
class ScriptSession:
    session_id: str
    script: ParsedScript
    user_role: str
    current_turn_index: int = 0
    finished: bool = False
