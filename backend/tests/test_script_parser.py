import pytest

from app.services.script_parser import ScriptParseError, parse_script

SAMPLE_SCRIPT = """A: Good morning. How can I help you?
B: I'd like to make a reservation.
A: Certainly. For how many people?
B: For two people."""


def test_parse_basic_dialogue() -> None:
    result = parse_script(SAMPLE_SCRIPT)

    assert result.roles == ["A", "B"]
    assert len(result.turns) == 4
    assert result.turns[0].index == 0
    assert result.turns[0].role == "A"
    assert result.turns[0].line == "Good morning. How can I help you?"
    assert result.turns[1].role == "B"
    assert result.turns[1].line == "I'd like to make a reservation."


def test_parse_long_role_names() -> None:
    raw_text = """Waiter: Good evening.
Customer: Table for two, please."""

    result = parse_script(raw_text)

    assert result.roles == ["Waiter", "Customer"]
    assert result.turns[0].role == "Waiter"
    assert result.turns[1].role == "Customer"


def test_parse_splits_only_on_first_colon() -> None:
    raw_text = "A: He said: hello there."

    result = parse_script(raw_text)

    assert result.turns[0].line == "He said: hello there."


def test_parse_ignores_empty_lines() -> None:
    raw_text = "A: Hi.\n\n\nB: Hello."

    result = parse_script(raw_text)

    assert len(result.turns) == 2
    assert result.roles == ["A", "B"]


def test_parse_roles_in_first_appearance_order() -> None:
    raw_text = """C: First.
A: Second.
B: Third.
A: Fourth."""

    result = parse_script(raw_text)

    assert result.roles == ["C", "A", "B"]


def test_parse_rejects_line_without_colon() -> None:
    with pytest.raises(ScriptParseError, match="Role: text"):
        parse_script("This is not a valid line")


def test_parse_rejects_empty_role() -> None:
    with pytest.raises(ScriptParseError, match="empty role"):
        parse_script(": Missing role")


def test_parse_empty_script_returns_empty_result() -> None:
    result = parse_script("\n\n")

    assert result.roles == []
    assert result.turns == []
