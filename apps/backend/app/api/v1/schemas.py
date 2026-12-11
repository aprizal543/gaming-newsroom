from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: Literal["alive", "ready", "not_ready"]
    dependencies: dict[str, str] | None = None


class SystemInfoResponse(BaseModel):
    name: str
    version: str
    environment: str
