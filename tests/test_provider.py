import pytest
from fastapi import HTTPException

from app.provider import chat_completions_url, resolve_model


def test_provider_prefix_in_model_name():
    assert resolve_model("openai/gpt-4o-mini", None, "ollama") == ("openai", "gpt-4o-mini")


def test_default_provider_is_used():
    assert resolve_model("llama3.2", None, "ollama") == ("ollama", "llama3.2")


def test_explicit_provider_is_used():
    assert resolve_model("model-x", "groq", "openai") == ("groq", "model-x")


def test_rejects_invalid_provider():
    with pytest.raises(HTTPException):
        resolve_model("../bad/model", None, "openai")


def test_builds_openai_compatible_endpoint():
    assert chat_completions_url("https://api.example/v1/") == "https://api.example/v1/chat/completions"
