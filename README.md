# teralink-chatbot
Core chatbot and public API of Teralink, an open-source AI assistant ecosystem.
# Teralink Chatbot

Core chatbot API of **Teralink**, an open-source AI assistant ecosystem built in public.

This service exposes a chat endpoint backed by an LLM, keeps conversation history per session, and runs serverless on AWS Lambda behind API Gateway.

## Features

- `POST /chat` — sends a message to the LLM and returns the reply
- Conversation history per session (`session_id`), capped at the last 20 messages
- System instructions that give the assistant its Teralink identity
- `GET /health` — health check endpoint
- Input validation (1 to 2,000 characters) and clean error handling (HTTP 502 on provider failure)
- Interactive API docs at `/docs` (Swagger UI)

## Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| API framework | FastAPI, Pydantic |
| LLM provider | OpenAI Responses API |
| Serverless adapter | Mangum |
| Cloud | AWS Lambda, API Gateway (HTTP API), S3 |
| Testing | pytest (LLM calls mocked) |
| CI | GitHub Actions |

## Architecture

```
Client → API Gateway (HTTP API) → AWS Lambda (FastAPI + Mangum) → OpenAI API
```

## Getting started

### Prerequisites

- Python 3.12
- An OpenAI API key

### Setup

```bash
git clone https://github.com/ElliasGoncalves/teralink-chatbot.git
cd teralink-chatbot
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements-dev.txt
```

Copy `.env.example` to `.env` and set your key:

```
OPENAI_API_KEY=your-key-here
```

### Run locally

```bash
uvicorn app.main:app --reload --port 8001
```

Open `http://localhost:8001/docs` to try the API.

### Example request

```bash
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, who are you?"}'
```

The response includes a `session_id`. Send it back with the next message to continue the same conversation.

## Testing

```bash
pytest -v
```

The tests mock the LLM call, so they run in under a second, cost nothing, and do not need an API key. GitHub Actions runs them on every push and pull request to `main`.

## Deployment

The API is deployed to AWS Lambda behind an API Gateway HTTP API. Build steps, configuration, and cost controls are documented in [docs/infrastructure.md](docs/infrastructure.md).

## Project status

Step 1 of the Teralink roadmap: text chat API in the cloud.

Next steps: voice, a home GPU server for local models, a router with fallback between providers, a market analyst, RAG with evaluations, an agent, a web dashboard, and a mobile app.

### Known limitations

- Conversation history is stored in memory and is lost when the server or Lambda environment restarts.
- The public API has no authentication or rate limiting yet.

## License

See [LICENSE](LICENSE).