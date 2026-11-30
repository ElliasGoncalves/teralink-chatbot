from openai import OpenAI

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)

SYSTEM_INSTRUCTIONS = (
    "You are Teralink, an open-source AI assistant. "
    "Answer clearly and concisely."
)

MAX_HISTORY = 20

conversations: dict[str, list[dict]] = {}


def ask_llm(session_id: str, message: str) -> str:
    history = conversations.setdefault(session_id, [])
    history.append({"role": "user", "content": message})

    response = client.responses.create(
        model=settings.model_name,
        instructions=SYSTEM_INSTRUCTIONS,
        input=history[-MAX_HISTORY:],
    )

    reply = response.output_text
    history.append({"role": "assistant", "content": reply})
    return reply