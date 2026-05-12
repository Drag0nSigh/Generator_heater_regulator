from __future__ import annotations

from ..domain.models import TunnelStatus
from ..domain.ports import IRequestQueue, IRequestWaiter, IStatusRegistry


class GetTunnelStatus:
    def __init__(
        self,
        queue: IRequestQueue,
        waiter: IRequestWaiter,
        status: IStatusRegistry,
    ) -> None:
        self._queue = queue
        self._waiter = waiter
        self._status = status

    def execute(self) -> TunnelStatus:
        depth = 0
        qsize = getattr(self._queue, "qsize", None)
        if callable(qsize):
            depth = qsize()
        return self._status.snapshot(
            queue_depth=depth,
            pending=self._waiter.pending_count(),
        )
