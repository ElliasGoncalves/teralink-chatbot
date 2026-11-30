from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_returns_reply_and_session_id(monkeypatch):
    monkeypatch.setattr(main, "ask_llm", lambda session_id, message: "Hello from mock")

    response = client.post("/chat", json={"message": "Hi"})

    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == "Hello from mock"
    assert data["session_id"]


def test_chat_keeps_given_session_id(monkeypatch):
    monkeypatch.setattr(main, "ask_llm", lambda session_id, message: "ok")

    response = client.post("/chat", json={"message": "Hi", "session_id": "abc123"})

    assert response.json()["session_id"] == "abc123"


def test_chat_rejects_empty_message():
    response = client.post("/chat", json={"message": ""})
    assert response.status_code == 422


def test_chat_returns_502_when_llm_fails(monkeypatch):
    def fail(session_id, message):
        raise RuntimeError("provider down")

    monkeypatch.setattr(main, "ask_llm", fail)

    response = client.post("/chat", json={"message": "Hi"})
    assert response.status_code == 502