from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


def test_transcribe_returns_text(monkeypatch):
    monkeypatch.setattr(main, "transcribe_audio", lambda filename, data: "hello world")

    response = client.post(
        "/voice/transcribe",
        files={"file": ("audio.mp3", b"fake-audio", "audio/mpeg")},
    )

    assert response.status_code == 200
    assert response.json()["text"] == "hello world"


def test_transcribe_rejects_unsupported_format():
    response = client.post(
        "/voice/transcribe",
        files={"file": ("notes.txt", b"not audio", "text/plain")},
    )
    assert response.status_code == 422


def test_transcribe_rejects_empty_file():
    response = client.post(
        "/voice/transcribe",
        files={"file": ("audio.mp3", b"", "audio/mpeg")},
    )
    assert response.status_code == 422


def test_transcribe_rejects_large_file():
    large_audio = b"0" * (main.MAX_AUDIO_BYTES + 1)
    response = client.post(
        "/voice/transcribe",
        files={"file": ("audio.mp3", large_audio, "audio/mpeg")},
    )
    assert response.status_code == 422


def test_transcribe_returns_502_when_provider_fails(monkeypatch):
    def fail(filename, data):
        raise RuntimeError("provider down")

    monkeypatch.setattr(main, "transcribe_audio", fail)

    response = client.post(
        "/voice/transcribe",
        files={"file": ("audio.mp3", b"fake-audio", "audio/mpeg")},
    )
    assert response.status_code == 502