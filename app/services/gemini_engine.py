from __future__ import annotations

import json
import logging

from app.schemas import TicketResponse

logger = logging.getLogger(__name__)


class GeminiEngine:
    def __init__(self, api_key: str, model_name: str = "gemini-1.5-flash") -> None:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        self._model = genai.GenerativeModel(model_name)

    def decide(self, ticket_text: str) -> TicketResponse:
        prompt = (
            "You are an assistant that triages customer support tickets. "
            "Return ONLY valid JSON (no markdown, no code fences) with keys: "
            "category, priority, sentiment, summary.\n\n"
            "Allowed values:\n"
            "- category: Billing | Tech Support | Sales | General Inquiry\n"
            "- priority: Low | Medium | High | Critical\n"
            "- sentiment: Positive | Neutral | Negative | Angry\n\n"
            f"Ticket Text: {ticket_text!r}\n"
        )

        response = self._model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"},
        )

        parsed = _safe_json_parse(getattr(response, "text", "") or "")
        parsed["engine_used"] = "gemini"

        return TicketResponse.model_validate(parsed)


def _safe_json_parse(text: str) -> dict:
    try:
        return json.loads(text)
    except Exception:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            candidate = text[start : end + 1]
            try:
                return json.loads(candidate)
            except Exception:
                logger.debug("Failed to parse extracted JSON candidate")
        raise ValueError("Model did not return valid JSON")
