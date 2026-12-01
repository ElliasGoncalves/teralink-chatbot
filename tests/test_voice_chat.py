import base64

from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)

FAKE_AUDIO = ("hello.m4a", b"fake-audio-bytes", "audio/mp4")
FAKE_MP3 = b"ID3fake-mp3-bytes"


def mock_pipeline(monkeypatch):
    monkeypatch.setattr(main, "transcribe_audio", lambda name, data: "Hello Teralink")
    monkeypatch.setattr(main, "ask_llm", lambda sid, msg: "Hi Elias")
    monkeypatch.setattr(main, "synthesize_speech", lambda text: FAKE_MP3)


def test_voice_chat_returns_transcript_reply_and_audio(monkeypatch):
    mock_pipeline(monkeypatch)
    response = client.post("/voice/chat", files={"file": FAKE_AUDIO})
    assert response.status_code == 200
    body = response.json()
    assert body["transcript"] == "Hello Teralink"
    assert body["reply"] == "Hi Elias"
    assert body["session_id"]
    assert base64.b64decode(body["audio_base64"]) == FAKE_MP3


def test_voice_chat_keeps_given_session_id(monkeypatch):
    mock_pipeline(monkeypatch)
    response = client.post(
        "/voice/chat", files={"file": FAKE_AUDIO}, data={"session_id": "abc-123"}
    )
    assert response.status_code == 200
    assert response.json()["session_id"] == "abc-123"


def test_voice_chat_rejects_unsupported_format():
    response = client.post(
        "/voice/chat", files={"file": ("notes.txt", b"text", "text/plain")}
    )
    assert response.status_code == 422


def test_voice_chat_returns_502_when_llm_fails(monkeypatch):
    mock_pipeline(monkeypatch)

    def fail(sid, msg):
        raise RuntimeError("llm down")

    monkeypatch.setattr(main, "ask_llm", fail)
    response = client.post("/voice/chat", files={"file": FAKE_AUDIO})
    assert response.status_code == 502


def test_voice_chat_returns_502_when_tts_fails(monkeypatch):
    mock_pipeline(monkeypatch)

    def fail(text):
        raise RuntimeError("tts down")

    monkeypatch.setattr(main, "synthesize_speech", fail)
    response = client.post("/voice/chat", files={"file": FAKE_AUDIO})
    assert response.status_code == 502