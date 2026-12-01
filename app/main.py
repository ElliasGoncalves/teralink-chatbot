from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, Response, UploadFile
from mangum import Mangum
from pydantic import BaseModel, Field

from app.config import settings
from app.llm import ask_llm
from app.speech import synthesize_speech, transcribe_audio

ALLOWED_AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".webm"}
MAX_AUDIO_BYTES = 5 * 1024 * 1024

app = FastAPI(
    title="Teralink Chatbot API",
    description="Core chatbot and public API of the Teralink AI assistant ecosystem.",
    version="0.1.0",
)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str | None = None


class ChatResponse(BaseModel):
    reply: str
    model: str
    session_id: str


class TranscriptionResponse(BaseModel):
    text: str


class SpeakRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)


@app.get("/health")
def health_check():
    return {"status": "ok", "environment": settings.app_env}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid4())
    try:
        reply = ask_llm(session_id, request.message)
    except Exception:
        raise HTTPException(status_code=502, detail="LLM provider error")
    return ChatResponse(reply=reply, model=settings.model_name, session_id=session_id)


@app.post("/voice/transcribe", response_model=TranscriptionResponse)
def transcribe(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()
    if extension not in ALLOWED_AUDIO_EXTENSIONS:
        raise HTTPException(status_code=422, detail="Unsupported audio format")

    data = file.file.read()
    if not data:
        raise HTTPException(status_code=422, detail="Empty audio file")
    if len(data) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=422, detail="Audio file is larger than 5 MB")

    try:
        text = transcribe_audio(file.filename, data)
    except Exception as exc:
        print(f"STT error: {exc!r}")
        raise HTTPException(status_code=502, detail="Speech-to-text provider error")

    return TranscriptionResponse(text=text)


@app.post("/voice/speak")
def speak(request: SpeakRequest):
    try:
        audio = synthesize_speech(request.text)
    except Exception as exc:
        print(f"TTS error: {exc!r}")
        raise HTTPException(status_code=502, detail="Text-to-speech provider error")

    return Response(content=audio, media_type="audio/mpeg")


handler = Mangum(app)