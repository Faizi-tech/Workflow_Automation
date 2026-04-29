# Calder AI Workflow Automation (AI Workflow System)

This project implements an end-to-end **AI workflow automation system** for **customer support ticket triage**.

**Workflow (input → processing → output)**
1. **Input:** raw customer ticket text (JSON)
2. **Processing:** decision engine classifies the ticket (LLM-based Gemini optional, otherwise deterministic rules)
3. **Output:** structured JSON (category, priority, sentiment, summary) suitable for downstream automation

## Features
- **FastAPI API architecture** with interactive Swagger docs
- **Decision engine system**
  - **Rules engine (default):** runs without any API keys
  - **Gemini engine (optional):** enable via environment variables
- **Structured outputs** validated by Pydantic
- **Logging + error handling**
  - Request correlation via `X-Request-ID`
  - Standardized error responses

## Project Structure
- `main.py` – compatibility entrypoint (`uvicorn main:app`)
- `app/main.py` – FastAPI app, routes, middleware, exception handlers
- `app/services/rules_engine.py` – rule-based decision system
- `app/services/gemini_engine.py` – Gemini decision system (optional)

## Setup

### 1) Create and activate a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) Configure environment (optional Gemini)
Copy `.env.example` to `.env` and set values.

- Default (no API key needed): uses **rules** engine.
- To enable Gemini: set `AI_ENGINE=gemini` and `GEMINI_API_KEY=...`.

### 4) Run the API
```bash
uvicorn main:app --reload
```

Open:
- Swagger UI: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

## API Usage

### Process a ticket
`POST /api/process-ticket`

Example:
```bash
curl -s -X POST http://127.0.0.1:8000/api/process-ticket \
  -H 'content-type: application/json' \
  -d '{"ticket_text":"I was charged twice for the same invoice. Please refund ASAP!"}'
```

Example response:
```json
{
  "category": "Billing",
  "priority": "High",
  "sentiment": "Angry",
  "summary": "I was charged twice for the same invoice.",
  "engine_used": "rules"
}
```

### Inspect engine configuration
`GET /api/engines`

## Environment Variables
- `AI_ENGINE` = `rules` (default) or `gemini`
- `GEMINI_API_KEY` = your Gemini API key (required for `AI_ENGINE=gemini`)
- `GEMINI_MODEL` = Gemini model name (optional; default: `gemini-1.5-flash`)
