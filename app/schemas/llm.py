"""Phase 1 wire formats and a deliberately small JSON capability probe."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    model: str = Field(min_length=1, max_length=128)
    messages: list[Message] = Field(min_length=1, max_length=4)


class FlavorProbe(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    name: str = Field(min_length=1, max_length=100)
    flavor: str = Field(min_length=1, max_length=1000)
    ingredients: list[str] = Field(min_length=1, max_length=10)


class ModelItem(BaseModel):
    id: str
    name: str


class ModelsResponse(BaseModel):
    data: list[ModelItem]
    method: Literal["GET", "POST"]
    http_status: int
    attempts: list[dict]
    elapsed_seconds: float


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    phase: Literal[1] = 1
