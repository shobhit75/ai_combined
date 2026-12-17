from typing import Any

from pydantic import BaseModel, Field, model_validator\nfrom typing import Literal


class ResponseFormat(BaseModel):\n    type: Literal["text", "json_object", "json_schema"]\n    json_schema: dict[str, Any] | None = None\n\n\nclass ChatCompletionRequest(BaseModel):
    model: str = Field(min_length=1, max_length=220)
    messages: list[dict[str, Any]] = Field(min_length=1)
    provider: str | None = Field(default=None, max_length=64)
    temperature: float | None = Field(default=None, ge=0, le=2)
    top_p: float | None = Field(default=None, ge=0, le=1)
    max_tokens: int | None = Field(default=None, ge=1, le=100000)
    stream: bool = False
    persist: bool = False
    conversation_id: str | None = Field(default=None, min_length=1, max_length=100)
    user: str | None = Field(default=None, max_length=200)
    response_format: ResponseFormat | None = None

    @model_validator(mode="after")
    def check_persistence(self):
        if self.persist and not self.conversation_id:
            raise ValueError("conversation_id is required when persist=true")
        if self.stream:
            raise ValueError("streaming is not supported by this initial gateway")
        return self
