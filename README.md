# Teralink Chatbot

Core chatbot API of **Teralink**, an open-source AI assistant ecosystem built in public.

This service exposes text and voice chat endpoints backed by an LLM, keeps conversation history per session, and runs serverless on AWS Lambda behind API Gateway at `https://api.teralink.dev`.

## Features

- `POST /chat` — sends a text message to the LLM and returns the reply
- `POST /voice/transcribe` — converts an audio file into text (speech-to-text)
- `POST /voice/speak` — converts text into spoken MP3 audio (text-to-speech)
- `POST /voice/chat` — full voice round trip: audio in, transcript, reply text and spoken reply out
- Conversation history per session (`session_id`), capped at the last 20 messages, shared across text and voice
- System instructions that give the assistant its Teralink identity
- `GET /health` — health check endpoint
- Input validation and clean error handling (HTTP 422 on invalid input, HTTP 502 on provider failure)
- API Gateway throttling to protect the public API
- Interactive API docs at `/docs` (Swagger UI)

## Tech stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| API framework | FastAPI, Pydantic |
| LLM provider | OpenAI Responses API |
| Speech | OpenAI speech-to-text and text-to-speech |
| Serverless adapter | Mangum |
| Cloud | AWS Lambda, API Gateway (HTTP API), S3, ACM |
| Testing | pytest (provider calls mocked) |
| CI | GitHub Actions |

## Architecture

```
Client → api.teralink.dev (API Gateway HTTP API) → AWS Lambda (FastAPI + Mangum) → OpenAI API
```

Voice chat pipeline:

```
Audio → speech-to-text → LLM → text-to-speech → JSON (transcript, reply, base64 MP3)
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
.venv\Scripts\activate   # Windows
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

### Example requests

Text chat:

```bash
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, who are you?"}'
```

The response includes a `session_id`. Send it back with the next message to continue the same conversation.

Text-to-speech:

```bash
curl -X POST http://localhost:8001/voice/speak \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello from Teralink"}' \
  -o reply.mp3
```

Voice chat (audio formats: mp3, wav, m4a, webm; max 5 MB):

```bash
curl -X POST http://localhost:8001/voice/chat \
  -F "file=@question.mp3" \
  -F "session_id=optional-session-id"
```

The response contains `transcript`, `reply`, `session_id` and `audio_base64` (MP3).

## Testing

```bash
pytest -v
```

The tests mock all provider calls, so they run in under a second, cost nothing, and do not need an API key. GitHub Actions runs them on every push and pull request to `main`.

## Deployment

The API is deployed to AWS Lambda behind an API Gateway HTTP API, with the custom domain `api.teralink.dev`. Build steps, configuration, and cost controls are documented in [docs/infrastructure.md](docs/infrastructure.md).

## Project status

Steps 1 and 2 of the Teralink roadmap are complete: text chat API in the cloud and a voice layer.

Next steps: a home GPU server for local models, a router with fallback between providers, a market analyst, RAG with evaluations, an agent, a web dashboard, and a mobile app.

### Known limitations

- Conversation history is stored in memory and is lost when the server or Lambda environment restarts.
- The public API has no authentication yet; usage is limited by API Gateway throttling.
- API Gateway HTTP APIs have a hard 30-second integration timeout, so long voice requests must finish within that limit.

## License

See [LICENSE](LICENSE).