from __future__ import annotations

import base64
import binascii

from pydantic import AliasChoices, BaseModel, ConfigDict, Field

from ..domain.models import ReplyEnvelope


class AgentReplyCommand(BaseModel):
    """Тело POST /agent/reply/{id} с wire-именами (bodyB64)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: int = Field(ge=100, le=599)
    headers: dict[str, str] = Field(default_factory=dict)
    body_b64: str = Field(
        default="",
        validation_alias=AliasChoices("bodyB64", "body_b64"),
    )

    def as_reply_envelope(self) -> ReplyEnvelope:
        raw = self.body_b64
        try:
            body = base64.b64decode(raw, validate=True) if raw else b""
        except binascii.Error:
            body = b""
        return ReplyEnvelope(status=self.status, headers=dict(self.headers), body=body)