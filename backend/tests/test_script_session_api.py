import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.script_session import clear_sessions

client = TestClient(app)

SAMPLE_SCRIPT = {
    "roles": ["A", "B"],
    "turns": [
        {"index": 0, "role": "A", "line": "Good morning. How can I help you?"},
        {"index": 1, "role": "B", "line": "I'd like to make a reservation."},
    ],
}


@pytest.fixture(autouse=True)
def reset_sessions() -> None:
    clear_sessions()


def test_start_and_advance_session_via_api() -> None:
    start_response = client.post(
        "/scripts/session/start",
        json={"script": SAMPLE_SCRIPT, "user_role": "B"},
    )
    assert start_response.status_code == 200
    start_data = start_response.json()
    assert start_data["next_action"] == "ai_speak"
    assert start_data["finished"] is False

    session_id = start_data["session_id"]
    advance_response = client.post(f"/scripts/session/{session_id}/advance")
    assert advance_response.status_code == 200
    advance_data = advance_response.json()
    assert advance_data["current_turn_index"] == 1
    assert advance_data["next_action"] == "user_speak"
    assert advance_data["reference_text"] == "I'd like to make a reservation."


def test_start_session_rejects_invalid_user_role() -> None:
    response = client.post(
        "/scripts/session/start",
        json={"script": SAMPLE_SCRIPT, "user_role": "C"},
    )

    assert response.status_code == 400


def test_advance_unknown_session_returns_404() -> None:
    response = client.post("/scripts/session/not-found/advance")

    assert response.status_code == 404
