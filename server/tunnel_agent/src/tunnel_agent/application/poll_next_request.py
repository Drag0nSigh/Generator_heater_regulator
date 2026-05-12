from __future__ import annotations

from ..domain.models import PendingRequest
from ..domain.ports import IRequestQueue, IStatusRegistry


class PollNextRequest:
    def __init__(
        self,
        queue: IRequestQueue,
        status: IStatusRegistry,
        max_wait_s: float,
    ) -> None:
        self._queue = queue
        self._status = status
        self._max_wait_s = max_wait_s

    async def execute(self, wait_s: int) -> PendingRequest | None:
        self._status.mark_poll()
        effective = max(1.0, min(float(wait_s), self._max_wait_s))
        return await self._queue.wait_next(effective)
