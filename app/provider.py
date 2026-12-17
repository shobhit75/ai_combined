import re

from fastapi import HTTPException


_PROVIDER_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$")


def resolve_model(model: str, provider: str | None, default_provider: str) -> tuple[str, str]:
    value = model.strip()
    if "/" in value:
        selected_provider, model_name = value.split("/", 1)
    else:
        selected_provider, model_name = (provider or default_provider), value

    selected_provider = selected_provider.lower().strip()
    model_name = model_name.strip()
    if not _PROVIDER_RE.fullmatch(selected_provider):
        raise HTTPException(status_code=400, detail="Invalid provider name")
    if not model_name or len(model_name) > 160:
        raise HTTPException(status_code=400, detail="Invalid model name")
    return selected_provider, model_name


def chat_completions_url(base_url: str) -> str:
    normalized = base_url.strip().rstrip("/")
    if not normalized.startswith(("https://", "http://")):
        raise HTTPException(status_code=502, detail="Provider base_url must use HTTP or HTTPS")
    if normalized.endswith("/chat/completions"):
        return normalized
    return normalized + "/chat/completions"
