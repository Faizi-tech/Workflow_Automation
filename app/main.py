from __future__ import annotations

import logging
import os

import anyio
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.logging_config import configure_logging, request_id_var
from app.middleware import RequestIdMiddleware
from app.schemas import ErrorResponse, TicketRequest, TicketResponse
from app.services.rules_engine import RulesEngine

load_dotenv()
configure_logging()

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Calder AI Workflow Automation",
    description="API for processing and automating a customer support triage workflow.",
    version="1.1.0",
)

app.add_middleware(RequestIdMiddleware)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(detail=str(exc.detail), request_id=request_id_var.get()).model_dump(),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            detail="Internal server error",
            request_id=request_id_var.get(),
        ).model_dump(),
    )


@app.get("/", tags=["meta"])
async def root():
    return {"message": "Welcome to the Calder AI Workflow Automation API"}


@app.get("/health", tags=["meta"])
async def health_check():
    return {"status": "active", "system": "healthy"}


@app.get("/api/engines", tags=["meta"])
async def engines():
    api_key_present = bool(os.getenv("GEMINI_API_KEY"))
    return {
        "mode": os.getenv("AI_ENGINE", "rules"),
        "gemini_configured": api_key_present,
        "gemini_model": os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        "available": [
            engine
            for engine in ["gemini" if api_key_present else None, "rules"]
            if engine
        ],
    }


def _select_engine():
    mode = (os.getenv("AI_ENGINE") or "rules").strip().lower()
    api_key = os.getenv("GEMINI_API_KEY")

    if mode == "rules":
        return ("rules", RulesEngine())

    if mode == "gemini" and not api_key:
        logger.warning("AI_ENGINE=gemini but GEMINI_API_KEY is missing; falling back to rules")
        return ("rules", RulesEngine())

    if mode in {"auto", "gemini"} and api_key:
        from app.services.gemini_engine import GeminiEngine

        model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        return ("gemini", GeminiEngine(api_key=api_key, model_name=model_name))

    return ("rules", RulesEngine())


@app.post(
    "/api/process-ticket",
    response_model=TicketResponse,
    responses={500: {"model": ErrorResponse}},
    tags=["workflow"],
)
async def process_ticket(request: TicketRequest):
    engine_name, engine = _select_engine()

    logger.info("Processing ticket using engine=%s", engine_name)

    if engine_name == "gemini":
        try:
            result: TicketResponse = await anyio.to_thread.run_sync(
                engine.decide, request.ticket_text
            )
            return result
        except Exception as e:
            logger.warning(
                "Gemini engine failed (%s); falling back to rules",
                f"{type(e).__name__}: {e}",
            )
            logger.debug("Gemini engine failure details", exc_info=True)

    return RulesEngine().decide(request.ticket_text)
