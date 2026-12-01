from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)

FAKE_MP3 = b"ID3fake-mp3-bytes"


def test_speak_returns_mp3(monkeypatch):
    monkeypatch.setattr(main, "synthesize_speech", lambda text: FAKE_MP3)
    response = client.post("/voice/speak", json={"text": "Hello from Teralink"})
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/mpeg"
    assert response.content == FAKE_MP3


def test_speak_rejects_empty_text():
    response = client.post("/voice/speak", json={"text": ""})
    assert response.status_code == 422


def test_speak_rejects_too_long_text():
    response = client.post("/voice/speak", json={"text": "a" * 2001})
    assert response.status_code == 422


def test_speak_returns_502_when_provider_fails(monkeypatch):
    def fail(text):
        raise RuntimeError("provider down")

    monkeypatch.setattr(main, "synthesize_speech", fail)
    response = client.post("/voice/speak", json={"text": "Hello"})
    assert response.status_code == 502