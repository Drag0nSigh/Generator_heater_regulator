from __future__ import annotations

from ..domain.models import TunnelStatus
from ..domain.ports import IClock, IStatusRegistry


class InMemoryStatusRegistry(IStatusRegistry):
    def __init__(self, clock: IClock, device_id: str) -> None:
        self._clock = clock
        self._device_id = device_id
        self._last_poll_ts = 0.0
        self._last_reply_ts = 0.0
        self._served = 0
        self._timeouts = 0

    def mark_poll(self) -> None:
        self._last_poll_ts = self._clock.now()

    def mark_reply(self) -> None:
        self._last_reply_ts = self._clock.now()
        self._served += 1

    def mark_timeout(self) -> None:
        self._timeouts += 1

    def snapshot(self, queue_depth: int, pending: int) -> TunnelStatus:
        return TunnelStatus(
            queue_depth=queue_depth,
            pending=pending,
            last_poll_ts=self._last_poll_ts,
            last_reply_ts=self._last_reply_ts,
            served=self._served,
            timeouts=self._timeouts,
            device_id=self._device_id,
        )
