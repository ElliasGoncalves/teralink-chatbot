from openai import OpenAI

from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


def ask_llm(message: str) -> str:
    response = client.responses.create(
        model=settings.model_name,
        input=message,
    )
    return response.output_text