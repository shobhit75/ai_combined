from typing import Any
from uuid import UUID

import httpx
from fastapi import HTTPException

from app.config import settings


def _headers() -> dict[str, str]:
    if not settings.secrets_internal_token:
        raise HTTPException(status_code=503, detail="Secrets service authentication is not configured")
    return {"X-Internal-Token": settings.secrets_internal_token}


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=settings.secrets_api_url.rstrip("/"),
        timeout=httpx.Timeout(settings.request_timeout_seconds, connect=10.0),
        headers=_headers(),
    )


async def _handle(response: httpx.Response, action: str) -> dict[str, Any]:
    if response.status_code == 401:
        raise HTTPException(status_code=503, detail="AI gateway cannot authenticate to the Secrets API")
    if response.status_code == 404:
        raise HTTPException(status_code=400, detail=f"Required app configuration was not found ({action})")
    if response.status_code >= 400:
        raise HTTPException(status_code=502, detail=f"Secrets API request failed ({action})")
    return response.json()


async def authorize_app(app_key: str) -> dict[str, str]:
    try:
        async with _client() as client:
            response = await client.post("/internal/authorize", json={"app_key": app_key})
            return await _handle(response, "app authorization")
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Secrets API is unavailable") from exc


async def get_provider_config(app_id: str, provider: str) -> dict[str, Any]:
    try:
        async with _client() as client:
            response = await client.get(f"/internal/apps/{UUID(app_id)}/providers/{provider}")
            return await _handle(response, "provider credentials")
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Secrets API is unavailable") from exc


async def put_conversation(app_id: str, conversation_id: str, value: dict[str, Any]) -> None:
    try:
        async with _client() as client:
            response = await client.put(
                f"/internal/apps/{UUID(app_id)}/data/conversations/{conversation_id}",
                json=value,
            )
            await _handle(response, "conversation persistence")
    except httpx.RequestError as exc:
        raise HTTPException(status_code=503, detail="Secrets API is unavailable") from exc


async def record_usage(
    app_id: str, provider: str, model: str, prompt_tokens: int, completion_tokens: int
) -> None:
    try:
        async with _client() as client:
            response = await client.post(
                "/internal/usage",
                json={
                    "app_id": app_id,
                    "provider": provider,
                    "model": model,
                    "prompt_tokens": max(0, prompt_tokens),
                    "completion_tokens": max(0, completion_tokens),
                },
            )
            if response.status_code >= 400:
                # Usage telemetry must not fail an otherwise successful model response.
                return
    except httpx.RequestError:
        return


async def secrets_health() -> bool:
    try:
        async with httpx.AsyncClient(
            base_url=settings.secrets_api_url.rstrip("/"), timeout=5.0
        ) as client:
            response = await client.get("/health/ready")
            return response.status_code == 200
    except httpx.RequestError:
        return False
