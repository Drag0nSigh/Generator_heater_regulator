from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class PendingRequest:
    id: str
    method: str
    path: str
    headers: Mapping[str, str]
    body: bytes
    created_at: float


@dataclass(frozen=True, slots=True)
class ReplyEnvelope:
    status: int
    headers: Mapping[str, str] = field(default_factory=dict)
    body: bytes = b""


@dataclass(frozen=True, slots=True)
class TunnelStatus:
    queue_depth: int
    pending: int
    last_poll_ts: float
    last_reply_ts: float
    served: int
    timeouts: int
    device_id: str
