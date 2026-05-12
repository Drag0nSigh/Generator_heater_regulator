from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class PolledRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    id: str = Field(min_length=1)
    method: str = Field(min_length=1)
    path: str
    headers: dict[str, str] = Field(default_factory=dict)
    body_b64: str = Field(serialization_alias="bodyB64")


class StatusPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    queue_depth: int = Field(ge=0, serialization_alias="queueDepth")
    pending: int = Field(ge=0)
    last_poll: float = Field(serialization_alias="lastPoll")
    last_reply: float = Field(serialization_alias="lastReply")
    served: int = Field(ge=0)
    timeouts: int = Field(ge=0)
    device_id: str = Field(min_length=1, serialization_alias="deviceId")
