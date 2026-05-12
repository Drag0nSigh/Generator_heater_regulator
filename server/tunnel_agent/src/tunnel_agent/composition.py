from __future__ import annotations

from dataclasses import dataclass

from fastapi import FastAPI

from .application.deliver_reply import DeliverReply
from .application.enqueue_request import EnqueuePublicRequest
from .application.get_status import GetTunnelStatus
from .application.poll_next_request import PollNextRequest
from .application.submit_agent_reply import SubmitAgentReply
from .config import Settings
from .domain.ports import (
    IAuthService,
    IClock,
    IRequestQueue,
    IRequestWaiter,
    IStatusRegistry,
)
from .infrastructure.auth import StaticTokenAuth
from .infrastructure.clock import SystemClock
from .infrastructure.in_memory_queue import InMemoryRequestQueue
from .infrastructure.in_memory_status import InMemoryStatusRegistry
from .infrastructure.in_memory_waiter import InMemoryRequestWaiter
from .presentation.api import build_app
from .presentation.deps import (
    AgentPollDeps,
    AgentReplyDeps,
    AgentStatusDeps,
    PresentationDeps,
    PublicTunnelDeps,
)


@dataclass
class Overrides:
    """Подмена портов (удобно в тестах)."""

    auth: IAuthService | None = None
    clock: IClock | None = None
    queue: IRequestQueue | None = None
    waiter: IRequestWaiter | None = None
    status: IStatusRegistry | None = None


def create_app(settings: Settings, overrides: Overrides | None = None) -> FastAPI:
    overrides = overrides or Overrides()

    clock: IClock = overrides.clock or SystemClock()
    auth: IAuthService = overrides.auth or StaticTokenAuth(
        device_token=settings.device_token,
        expected_device_id=settings.device_id,
    )
    queue: IRequestQueue = overrides.queue or InMemoryRequestQueue()
    waiter: IRequestWaiter = overrides.waiter or InMemoryRequestWaiter()
    status: IStatusRegistry = overrides.status or InMemoryStatusRegistry(
        clock=clock,
        device_id=settings.device_id,
    )

    enqueue = EnqueuePublicRequest(
        queue=queue,
        waiter=waiter,
        status=status,
        clock=clock,
        public_timeout_s=settings.public_timeout_s,
    )
    poll = PollNextRequest(
        queue=queue,
        status=status,
        max_wait_s=settings.poll_max_wait_s,
    )
    deliver = DeliverReply(
        waiter=waiter,
        status=status,
        max_body_bytes=settings.max_body_bytes,
    )
    submit_reply = SubmitAgentReply(deliver)
    get_status = GetTunnelStatus(queue=queue, waiter=waiter, status=status)

    return build_app(
        PresentationDeps(
            agent_poll=AgentPollDeps(auth=auth, poll=poll),
            agent_reply=AgentReplyDeps(auth=auth, submit_reply=submit_reply),
            agent_status=AgentStatusDeps(auth=auth, get_status=get_status),
            public_tunnel=PublicTunnelDeps(enqueue=enqueue),
        )
    )
