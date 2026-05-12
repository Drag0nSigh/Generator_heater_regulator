from __future__ import annotations

from collections.abc import Awaitable
from typing import Protocol, runtime_checkable

from .models import PendingRequest, ReplyEnvelope, TunnelStatus


@runtime_checkable
class IClock(Protocol):
    def now(self) -> float: ...


@runtime_checkable
class IAuthService(Protocol):
    """Bearer и при необходимости X-Device-Id."""

    def verify_token(self, authorization_header: str | None) -> None: ...

    def verify_device(self, device_id_header: str | None) -> None: ...


@runtime_checkable
class IRequestQueue(Protocol):
    """Очередь входящих HTTP-запросов для long-poll."""

    async def put(self, request: PendingRequest) -> None: ...

    async def wait_next(self, timeout_s: float) -> PendingRequest | None: ...


@runtime_checkable
class IRequestWaiter(Protocol):
    """По id запроса — future, пока ждём ответ устройства."""

    def register(self, request: PendingRequest) -> Awaitable[ReplyEnvelope]:
        """Future на этот запрос (его закроет reply)."""

    def resolve(self, request_id: str, reply: ReplyEnvelope) -> bool:
        """False, если такого id уже нет или future уже не ждёт."""

    def discard(self, request_id: str) -> None: ...

    def pending_count(self) -> int: ...


@runtime_checkable
class IStatusRegistry(Protocol):
    """Счётчики и время для /agent/status."""

    def mark_poll(self) -> None: ...

    def mark_reply(self) -> None: ...

    def mark_timeout(self) -> None: ...

    def snapshot(self, queue_depth: int, pending: int) -> TunnelStatus: ...
