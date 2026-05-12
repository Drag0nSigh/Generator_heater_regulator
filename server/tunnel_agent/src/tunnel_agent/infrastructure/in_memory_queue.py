from __future__ import annotations

import asyncio

from ..domain.models import PendingRequest
from ..domain.ports import IRequestQueue


class InMemoryRequestQueue(IRequestQueue):
    def __init__(self, max_size: int = 0) -> None:
        self._queue: asyncio.Queue[PendingRequest] = asyncio.Queue(maxsize=max_size)

    async def put(self, request: PendingRequest) -> None:
        await self._queue.put(request)

    async def wait_next(self, timeout_s: float) -> PendingRequest | None:
        try:
            async with asyncio.timeout(timeout_s):
                return await self._queue.get()
        except TimeoutError:
            return None

    def qsize(self) -> int:
        return self._queue.qsize()
