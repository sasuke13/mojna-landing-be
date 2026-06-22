from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CalendlyClickPayload(BaseModel):
    model_config = ConfigDict(extra="allow")

    link_id: str | None = None
    context: dict[str, Any] = Field(default_factory=dict)


class CalendlyClickResponse(BaseModel):
    event_id: UUID
    notified: bool
