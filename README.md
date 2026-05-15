# AI Capability Service

A minimal, production-ready backend service for unified model capability invocation. Built with **FastAPI** and integrated with real LLM APIs (OpenAI-compatible).

## Features

- **Unified Interface** — Single `POST /v1/capabilities/run` endpoint for all capabilities
- **text_summary** — Summarize text to a specified max length
- **text_translate** — Translate text to a target language
- **Real LLM Integration** — Connects to OpenAI-compatible APIs; falls back to mock logic when no API key is configured
- **Production-ready** — Structured logging, request timing, error handling, Docker support
- **Extensible** — Add new capabilities with a simple `@register` decorator

## Quick Start

### 1. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and set your LLM_API_KEY (optional — service works without it using mock logic)
```

### 3. Run the server

```bash
python -m app.main
```

The server starts at `http://localhost:8000`.

### 4. Or use Docker

```bash
docker compose up --build
```

## API Usage

### Health Check

```bash
curl http://localhost:8000/health
```

### Text Summary

```bash
curl -X POST http://localhost:8000/v1/capabilities/run \
  -H "Content-Type: application/json" \
  -d '{
    "capability": "text_summary",
    "input": {
      "text": "Artificial intelligence is a branch of computer science that aims to create intelligent machines. It has become an essential part of the technology industry. Research associated with artificial intelligence is highly technical and specialized.",
      "max_length": 120
    },
    "request_id": "test-001"
  }'
```

### Text Translate

```bash
curl -X POST http://localhost:8000/v1/capabilities/run \
  -H "Content-Type: application/json" \
  -d '{
    "capability": "text_translate",
    "input": {
      "text": "Hello, how are you today?",
      "target_lang": "zh"
    },
    "request_id": "test-002"
  }'
```

### Error Example (unknown capability)

```bash
curl -X POST http://localhost:8000/v1/capabilities/run \
  -H "Content-Type: application/json" \
  -d '{
    "capability": "unknown_task",
    "input": {}
  }'
```

## Running Tests

```bash
pytest tests/ -v
```

## Project Structure

```
├── app/
│   ├── main.py                 # FastAPI app & endpoint
│   ├── config.py               # Settings from .env
│   ├── models.py               # Request/response schemas
│   └── capabilities/
│       ├── registry.py         # Capability registration system
│       ├── llm_client.py       # Shared LLM client (OpenAI-compatible)
│       ├── text_summary.py     # Summary capability
│       └── text_translate.py   # Translation capability
├── tests/
│   └── test_capabilities.py    # API tests
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── requirements.txt
└── README.md
```

## Adding a New Capability

1. Create a new file in `app/capabilities/`:

```python
from app.capabilities.registry import register
from app.capabilities.llm_client import chat, get_client

@register("my_capability")
async def my_capability(input_data: dict) -> dict:
    text = input_data.get("text")
    if not text:
        raise ValueError("'text' field is required")
    result = await chat("Your system prompt", text)
    return {"result": result}
```

2. Import it in `app/main.py`:

```python
import app.capabilities.my_capability  # noqa: F401
```

Done — the capability is now available at `POST /v1/capabilities/run`.
