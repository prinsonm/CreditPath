from typing import Literal

from pydantic import BaseModel


class DependencyStatus(BaseModel):
    ok: bool
    detail: str


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    mode: Literal["full", "demo"]
    version: str
    dependencies: dict[str, DependencyStatus]
