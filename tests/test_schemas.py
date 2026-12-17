from pydantic import ValidationError
import pytest

from app.schemas import ChatCompletionRequest


def test_accepts_json_object_response_format():
    request = ChatCompletionRequest(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": "Return metadata as JSON"}],
        response_format={"type": "json_object"},
    )
    assert request.response_format == {"type": "json_object"}


def test_response_format_is_optional_for_existing_clients():
    request = ChatCompletionRequest(
        model="openai/gpt-4o-mini",
        messages=[{"role": "user", "content": "Hello"}],
    )
    assert request.response_format is None


def test_streaming_remains_rejected():
    with pytest.raises(ValidationError):
        ChatCompletionRequest(
            model="openai/gpt-4o-mini",
            messages=[{"role": "user", "content": "Hello"}],
            stream=True,
        )
