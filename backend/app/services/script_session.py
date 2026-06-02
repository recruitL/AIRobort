from uuid import uuid4

from app.models import ScriptSession
from app.schemas import (
    AdvanceSessionResponse,
    ParsedScript,
    SessionTurnState,
    StartSessionResponse,
)

_sessions: dict[str, ScriptSession] = {}


class SessionError(ValueError):
    pass


class SessionNotFoundError(SessionError):
    pass


class SessionFinishedError(SessionError):
    pass


def _build_turn_state(session: ScriptSession) -> SessionTurnState:
    if session.finished or session.current_turn_index >= len(session.script.turns):
        return SessionTurnState(
            current_turn_index=session.current_turn_index,
            finished=True,
        )

    turn = session.script.turns[session.current_turn_index]
    is_user_turn = turn.role == session.user_role

    return SessionTurnState(
        current_turn_index=session.current_turn_index,
        next_action="user_speak" if is_user_turn else "ai_speak",
        line=turn.line,
        reference_text=turn.line if is_user_turn else None,
        finished=False,
    )


def _validate_session_input(script: ParsedScript, user_role: str) -> None:
    if not script.turns:
        raise SessionError("Script must contain at least one turn.")

    if user_role not in script.roles:
        raise SessionError(f"User role '{user_role}' is not in script roles.")


def start_session(script: ParsedScript, user_role: str) -> StartSessionResponse:
    _validate_session_input(script, user_role)

    session_id = str(uuid4())
    session = ScriptSession(
        session_id=session_id,
        script=script,
        user_role=user_role,
    )
    _sessions[session_id] = session

    state = _build_turn_state(session)
    return StartSessionResponse(session_id=session_id, **state.model_dump())


def advance_session(session_id: str) -> AdvanceSessionResponse:
    session = _sessions.get(session_id)
    if session is None:
        raise SessionNotFoundError(f"Session '{session_id}' not found.")

    if session.finished:
        raise SessionFinishedError("Session is already finished.")

    session.current_turn_index += 1
    if session.current_turn_index >= len(session.script.turns):
        session.finished = True

    state = _build_turn_state(session)
    return AdvanceSessionResponse(**state.model_dump())


def clear_sessions() -> None:
    _sessions.clear()
