import pytest

from app.schemas import ParsedScript, ScriptTurn
from app.services.script_session import (
    SessionError,
    SessionFinishedError,
    SessionNotFoundError,
    advance_session,
    clear_sessions,
    start_session,
)

SAMPLE_SCRIPT = ParsedScript(
    roles=["A", "B"],
    turns=[
        ScriptTurn(index=0, role="A", line="Good morning. How can I help you?"),
        ScriptTurn(index=1, role="B", line="I'd like to make a reservation."),
        ScriptTurn(index=2, role="A", line="Certainly. For how many people?"),
        ScriptTurn(index=3, role="B", line="For two people."),
    ],
)


@pytest.fixture(autouse=True)
def reset_sessions() -> None:
    clear_sessions()


def test_start_session_first_turn_is_ai_for_user_b() -> None:
    result = start_session(SAMPLE_SCRIPT, user_role="B")

    assert result.session_id
    assert result.current_turn_index == 0
    assert result.next_action == "ai_speak"
    assert result.line == "Good morning. How can I help you?"
    assert result.reference_text is None
    assert result.finished is False


def test_advance_to_user_turn() -> None:
    started = start_session(SAMPLE_SCRIPT, user_role="B")

    result = advance_session(started.session_id)

    assert result.current_turn_index == 1
    assert result.next_action == "user_speak"
    assert result.line == "I'd like to make a reservation."
    assert result.reference_text == "I'd like to make a reservation."
    assert result.finished is False


def test_advance_through_entire_session() -> None:
    started = start_session(SAMPLE_SCRIPT, user_role="B")
    session_id = started.session_id

    advance_session(session_id)
    advance_session(session_id)
    advance_session(session_id)
    finished = advance_session(session_id)

    assert finished.current_turn_index == 4
    assert finished.finished is True
    assert finished.next_action is None
    assert finished.line is None


def test_start_session_rejects_unknown_user_role() -> None:
    with pytest.raises(SessionError, match="not in script roles"):
        start_session(SAMPLE_SCRIPT, user_role="C")


def test_start_session_rejects_empty_turns() -> None:
    empty_script = ParsedScript(roles=["A"], turns=[])

    with pytest.raises(SessionError, match="at least one turn"):
        start_session(empty_script, user_role="A")


def test_advance_unknown_session_raises_not_found() -> None:
    with pytest.raises(SessionNotFoundError):
        advance_session("missing-session-id")


def test_advance_finished_session_raises_error() -> None:
    started = start_session(SAMPLE_SCRIPT, user_role="B")
    session_id = started.session_id

    for _ in range(len(SAMPLE_SCRIPT.turns)):
        advance_session(session_id)

    with pytest.raises(SessionFinishedError):
        advance_session(session_id)
