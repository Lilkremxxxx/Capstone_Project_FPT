from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class HeartbeatIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    gpu: str | None = Field(default=None, max_length=120)
    vram_gb: float | None = None
    status: str = Field(default="idle", max_length=20)
    info: dict[str, Any] = Field(default_factory=dict)


class ExperimentIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    direction: str | None = Field(default=None, max_length=20)
    encoder: str | None = Field(default=None, max_length=120)
    note: str = ""


class RunIn(BaseModel):
    experiment: str = Field(min_length=1, max_length=120)
    name: str = Field(min_length=1, max_length=120)
    machine: str | None = Field(default=None, max_length=60)
    params_count: int | None = None
    vram_gb: float | None = None
    config: dict[str, Any] = Field(default_factory=dict)


class EventIn(BaseModel):
    epoch: int | None = None
    step: int | None = None
    metrics: dict[str, Any] = Field(default_factory=dict)
    message: str | None = Field(default=None, max_length=2000)


class FinishIn(BaseModel):
    status: Literal["done", "failed"] = "done"
    train_seconds: float | None = None
    vram_gb: float | None = None
    params_count: int | None = None


class TokenIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
