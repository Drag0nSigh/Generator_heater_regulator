from __future__ import annotations

import asyncio

from ..domain.models import PendingRequest, ReplyEnvelope
from ..domain.ports import IRequestWaiter


class InMemoryRequestWaiter(IRequestWaiter):
    def __init__(self) -> None:
        self._futures: dict[str, asyncio.Future[ReplyEnvelope]] = {}

    def register(self, request: PendingRequest) -> asyncio.Future[ReplyEnvelope]:
        loop = asyncio.get_running_loop()
        future: asyncio.Future[ReplyEnvelope] = loop.create_future()
        self._futures[request.id] = future
        return future

    def resolve(self, request_id: str, reply: ReplyEnvelope) -> bool:
        future = self._futures.pop(request_id, None)
        if future is None or future.done():
            return False
        future.set_result(reply)
        return True

    def discard(self, request_id: str) -> None:
        future = self._futures.pop(request_id, None)
        if future is not None and not future.done():
            future.cancel()

    def pending_count(self) -> int:
        return len(self._futures)
