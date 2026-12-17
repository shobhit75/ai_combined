import logging
import re
from typing import Any

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.provider import chat_completions_url, resolve_model
from app.schemas import ChatCompletionRequest
from app.secrets_client import (
    authorize_app,
    get_provider_config,
    put_conversation,
    record_usage,
    secrets_health,
)

logger = logging.getLogger("ai_combined")
_CONVERSATION_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9._-]{0,99}$")

app = FastAPI(
    title="AI Combined Gateway",
    version="1.0.0",
    description="One OpenAI-compatible chat API for all connected projects.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-App-Key"],
)


def extract_app_key(request: Request) -> str:
    app_key = request.headers.get("x-app-key", "").strip()
    if not app_key:
        authorization = request.headers.get("authorization", "")
        if authorization.lower().startswith("bearer "):
            app_key = authorization[7:].strip()
    if not app_key:
        raise HTTPException(status_code=401, detail="An app key is required")
    return app_key


@app.get("/")
async def root():
    return {
        "service": settings.service_name,
        "status": "ok",
        "chat_endpoint": "/v1/chat/completions",
        "docs": "/docs",
    }


@app.get("/healthz")
async def healthz():
    return {"status": "ok", "service": settings.service_name}


@app.get("/health/ready")
async def ready():
    if not settings.secrets_internal_token:
        raise HTTPException(status_code=503, detail="Secrets service authentication is not configured")
    if not await secrets_health():
        raise HTTPException(status_code=503, detail="Secrets API is not ready")
    return {"status": "ready", "secrets_api": "ok"}


@app.post("/v1/chat/completions")
async def chat_completions(
    body: ChatCompletionRequest,
    request: Request,
    x_app_key: str | None = Header(default=None, alias="X-App-Key"),
):
    # Use the explicit header first, then the conventional OpenAI bearer-key header.
    app_key = x_app_key.strip() if x_app_key else extract_app_key(request)
    application = await authorize_app(app_key)
    app_id = application["app_id"]

    provider, model_name = resolve_model(body.model, body.provider, settings.default_provider)
    provider_config = await get_provider_config(app_id, provider)
    base_url = str(provider_config.get("base_url", "")).rstrip("/")
    endpoint = chat_completions_url(base_url)

    payload: dict[str, Any] = {
        "model": model_name,
        "messages": body.messages,
        "stream": False,
    }
    if body.temperature is not None:
        payload["temperature"] = body.temperature
    if body.top_p is not None:
        payload["top_p"] = body.top_p
    if body.max_tokens is not None:
        payload["max_tokens"] = body.max_tokens
    if body.user:
        payload["user"] = body.user
    if body.response_format:
        payload["response_format"] = body.response_format.model_dump(exclude_none=True)

    headers = {"Content-Type": "application/json"}
    api_key = str(provider_config.get("api_key", "")).strip()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(settings.request_timeout_seconds, connect=10.0)
        ) as client:
            upstream = await client.post(endpoint, json=payload, headers=headers)
    except httpx.TimeoutException as exc:
        raise HTTPException(status_code=504, detail="Model provider timed out") from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=502, detail="Could not reach the model provider") from exc

    if upstream.status_code >= 400:
        logger.warning("Provider request failed: provider=%s status=%s", provider, upstream.status_code)
        raise HTTPException(
            status_code=502,
            detail={"message": "Model provider returned an error", "provider_status": upstream.status_code},
        )
    try:
        result = upstream.json()
    except ValueError as exc:
        raise HTTPException(status_code=502, detail="Model provider returned invalid JSON") from exc

    if body.persist and body.conversation_id:
        if not _CONVERSATION_ID_RE.fullmatch(body.conversation_id):
            raise HTTPException(status_code=400, detail="Invalid conversation_id")
        choices = result.get("choices") or []
        assistant_message = choices[0].get("message") if choices else None
        stored_messages = list(body.messages)
        if assistant_message:
            stored_messages.append(assistant_message)
        await put_conversation(
            app_id,
            body.conversation_id,
            {"model": body.model, "messages": stored_messages},
        )

    usage = result.get("usage") or {}
    await record_usage(
        app_id,
        provider,
        model_name,
        int(usage.get("prompt_tokens") or 0),
        int(usage.get("completion_tokens") or 0),
    )
    return result
