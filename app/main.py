from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.config import settings
from app.llm import ask_llm

app = FastAPI(
    title="Teralink Chatbot API",
    description="Core chatbot and public API of the Teralink AI assistant ecosystem.",
    version="0.1.0",
)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    reply: str
    model: str


@app.get("/health")
def health_check():
    return {"status": "ok", "environment": settings.app_env}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        reply = ask_llm(request.message)
    except Exception:
        raise HTTPException(status_code=502, detail="LLM provider error")
    return ChatResponse(reply=reply, model=settings.model_name)