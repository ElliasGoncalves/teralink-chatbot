from app.config import settings
from app.llm import client


def transcribe_audio(filename: str, data: bytes) -> str:
    result = client.audio.transcriptions.create(
        model=settings.stt_model,
        file=(filename, data),
    )
    return result.text