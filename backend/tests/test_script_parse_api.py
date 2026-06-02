from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

SAMPLE_SCRIPT = """A: Good morning. How can I help you?
B: I'd like to make a reservation."""


def test_parse_script_endpoint_success() -> None:
    response = client.post(
        "/scripts/parse",
        json={"raw_text": SAMPLE_SCRIPT},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["roles"] == ["A", "B"]
    assert len(data["turns"]) == 2
    assert data["turns"][0]["role"] == "A"
    assert data["turns"][1]["role"] == "B"


def test_parse_script_endpoint_rejects_invalid_line() -> None:
    response = client.post(
        "/scripts/parse",
        json={"raw_text": "not a valid script line"},
    )

    assert response.status_code == 400
    assert "Role: text" in response.json()["detail"]


def test_parse_script_endpoint_rejects_empty_text() -> None:
    response = client.post(
        "/scripts/parse",
        json={"raw_text": ""},
    )

    assert response.status_code == 422
