from __future__ import annotations

from ..domain.models import ReplyEnvelope
from ..domain.ports import IRequestWaiter, IStatusRegistry


class DeliverReply:
    """Ответ по id; слишком большое тело — 502. True, если этот id ещё ждали."""

    _TOO_LARGE = ReplyEnvelope(
        status=502,
        headers={"Content-Type": "text/plain; charset=utf-8"},
        body=b"body too large",
    )

    def __init__(
        self,
        waiter: IRequestWaiter,
        status: IStatusRegistry,
        max_body_bytes: int,
    ) -> None:
        self._waiter = waiter
        self._status = status
        self._max_body_bytes = max_body_bytes

    def execute(self, request_id: str, reply: ReplyEnvelope) -> bool:
        if len(reply.body) > self._max_body_bytes:
            delivered = self._waiter.resolve(request_id, self._TOO_LARGE)
        else:
            delivered = self._waiter.resolve(request_id, reply)
        if delivered:
            self._status.mark_reply()
        return delivered
