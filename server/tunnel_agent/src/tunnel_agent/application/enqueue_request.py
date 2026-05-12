from __future__ import annotations

import asyncio
import secrets
from collections.abc import Mapping

from ..domain.exceptions import TunnelTimeout
from ..domain.models import PendingRequest, ReplyEnvelope
from ..domain.ports import IClock, IRequestQueue, IRequestWaiter, IStatusRegistry


class EnqueuePublicRequest:
    def __init__(
        self,
        queue: IRequestQueue,
        waiter: IRequestWaiter,
        status: IStatusRegistry,
        clock: IClock,
        public_timeout_s: float,
    ) -> None:
        self._queue = queue
        self._waiter = waiter
        self._status = status
        self._clock = clock
        self._timeout_s = public_timeout_s

    async def execute(
        self,
        method: str,
        path: str,
        headers: Mapping[str, str],
        body: bytes,
    ) -> ReplyEnvelope:
        request = PendingRequest(
            id=secrets.token_urlsafe(12),
            method=method,
            path=path,
            headers=dict(headers),
            body=body,
            created_at=self._clock.now(),
        )
        future = self._waiter.register(request)
        await self._queue.put(request)
        try:
            async with asyncio.timeout(self._timeout_s):
                return await future
        except TimeoutError as e:
            self._status.mark_timeout()
            self._waiter.discard(request.id)
            raise TunnelTimeout() from e
