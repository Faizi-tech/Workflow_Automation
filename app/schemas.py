from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["Billing", "Tech Support", "Sales", "General Inquiry"]
Priority = Literal["Low", "Medium", "High", "Critical"]
Sentiment = Literal["Positive", "Neutral", "Negative", "Angry"]
EngineUsed = Literal["gemini", "rules"]


class TicketRequest(BaseModel):
    ticket_text: str = Field(
        ..., min_length=1, description="The raw text of the customer support ticket."
    )
    customer_id: str | None = Field(
        default=None, description="Optional customer identifier for internal routing."
    )
    channel: str | None = Field(
        default=None, description="Optional source channel (email/chat/phone/etc.)."
    )


class TicketResponse(BaseModel):
    category: Category = Field(..., description="Ticket category")
    priority: Priority = Field(..., description="Business priority")
    sentiment: Sentiment = Field(..., description="Customer sentiment")
    summary: str = Field(..., description="A one-sentence summary of the issue.")

    engine_used: EngineUsed = Field(
        ..., description="Which decision engine produced the result."
    )


class ErrorResponse(BaseModel):
    detail: str
    request_id: str | None = None
