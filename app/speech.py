from app.config import settings
from app.llm import client


def transcribe_audio(filename: str, data: bytes) -> str:
    result = client.audio.transcriptions.create(
        model=settings.stt_model,
        file=(filename, data),
    )
    return result.text


def synthesize_speech(text: str) -> bytes:
    result = client.audio.speech.create(
        model=settings.tts_model,
        voice=settings.tts_voice,
        input=text,
        response_format="mp3",
    )
    return result.content