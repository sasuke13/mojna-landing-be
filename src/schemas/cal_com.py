from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CalComWebhook(BaseModel):
    model_config = ConfigDict(extra="allow")

    triggerEvent: str
    createdAt: datetime | None = None
    payload: dict[str, Any] = Field(default_factory=dict)


class CalComWebhookResponse(BaseModel):
    event_id: UUID
    trigger_event: str
    notified: bool
