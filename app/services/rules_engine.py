from __future__ import annotations

import re

from app.schemas import Category, EngineUsed, Priority, Sentiment, TicketResponse


class RulesEngine:
    name: EngineUsed = "rules"

    def decide(self, ticket_text: str) -> TicketResponse:
        text = ticket_text.strip()
        lower = text.lower()

        category: Category = self._category(lower)
        priority: Priority = self._priority(lower)
        sentiment: Sentiment = self._sentiment(text)
        summary = self._summary(text)

        return TicketResponse(
            category=category,
            priority=priority,
            sentiment=sentiment,
            summary=summary,
            engine_used=self.name,
        )

    def _category(self, lower: str) -> Category:
        billing = ["refund", "invoice", "charged", "charge", "payment", "billing", "card"]
        tech = [
            "error",
            "bug",
            "crash",
            "issue",
            "broken",
            "login",
            "password",
            "reset",
            "cannot",
            "can't",
            "unable",
            "fail",
            "failure",
            "down",
            "outage",
        ]
        sales = ["price", "pricing", "quote", "demo", "trial", "upgrade", "plan"]

        if any(k in lower for k in billing):
            return "Billing"
        if any(k in lower for k in tech):
            return "Tech Support"
        if any(k in lower for k in sales):
            return "Sales"
        return "General Inquiry"

    def _priority(self, lower: str) -> Priority:
        critical_markers = ["outage", "down", "data loss", "security", "breach"]
        high_markers = ["urgent", "asap", "immediately", "can't access", "cannot access"]
        medium_markers = ["soon", "please help", "help", "issue"]

        if any(k in lower for k in critical_markers):
            return "Critical"
        if any(k in lower for k in high_markers):
            return "High"
        if any(k in lower for k in medium_markers):
            return "Medium"
        return "Low"

    def _sentiment(self, text: str) -> Sentiment:
        lower = text.lower()
        angry = ["furious", "angry", "unacceptable", "worst", "ridiculous"]
        negative = ["frustrated", "disappointed", "terrible", "bad", "hate"]
        positive = ["thanks", "thank you", "great", "love", "awesome"]

        exclamations = text.count("!")
        shouting = sum(1 for w in re.findall(r"\b[A-Z]{3,}\b", text))

        if any(k in lower for k in angry) or exclamations >= 3 or shouting >= 2:
            return "Angry"
        if any(k in lower for k in negative):
            return "Negative"
        if any(k in lower for k in positive):
            return "Positive"
        return "Neutral"

    def _summary(self, text: str) -> str:
        compact = " ".join(text.split())
        first_sentence = re.split(r"(?<=[.!?])\s+", compact, maxsplit=1)[0]
        if not first_sentence:
            first_sentence = compact
        words = first_sentence.split()
        if len(words) > 25:
            first_sentence = " ".join(words[:25]).rstrip(".,;:") + "…"
        return first_sentence
