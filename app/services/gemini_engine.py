from __future__ import annotations

import json
import logging

from app.schemas import TicketResponse

logger = logging.getLogger(__name__)


class GeminiEngine:
    """Gemini decision engine.

    Prefers the new `google-genai` SDK; falls back to legacy `google-generativeai` if needed.
    """

    def __init__(self, api_key: str, model_name: str = "gemini-2.0-flash") -> None:
        self._model_name = model_name

        self._client = None
        self._types = None
        self._legacy_model = None

        try:
            from google import genai
            from google.genai import types

            self._client = genai.Client(api_key=api_key)
            self._types = types
            self._backend = "google-genai"
        except ImportError:
            import google.generativeai as genai

            genai.configure(api_key=api_key)
            self._legacy_model = genai.GenerativeModel(model_name)
            self._backend = "google-generativeai"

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

        text = ""
        if self._client is not None:
            response = self._client.models.generate_content(
                model=self._model_name,
                contents=prompt,
                config=self._types.GenerateContentConfig(
                    responseMimeType="application/json"
                ),
            )
            text = getattr(response, "text", "") or ""
        elif self._legacy_model is not None:
            response = self._legacy_model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"},
            )
            text = getattr(response, "text", "") or ""
        else:
            raise RuntimeError("Gemini engine is not configured")

        parsed = _safe_json_parse(text)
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
