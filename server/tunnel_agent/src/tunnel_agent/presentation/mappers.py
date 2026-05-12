from __future__ import annotations

import base64

from ..domain.models import PendingRequest, TunnelStatus
from .schemas import PolledRequest, StatusPayload


def polled_request_from_pending(pending: PendingRequest) -> PolledRequest:
    return PolledRequest(
        id=pending.id,
        method=pending.method,
        path=pending.path,
        headers=dict(pending.headers),
        body_b64=base64.b64encode(pending.body).decode("ascii"),
    )


def status_payload_from_snapshot(snap: TunnelStatus) -> StatusPayload:
    return StatusPayload(
        queue_depth=snap.queue_depth,
        pending=snap.pending,
        last_poll=snap.last_poll_ts,
        last_reply=snap.last_reply_ts,
        served=snap.served,
        timeouts=snap.timeouts,
        device_id=snap.device_id,
    )
