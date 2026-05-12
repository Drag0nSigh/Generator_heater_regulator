"""Узкие наборы зависимостей на маршрут (ISP)."""
from __future__ import annotations

from dataclasses import dataclass

from ..application.enqueue_request import EnqueuePublicRequest
from ..application.get_status import GetTunnelStatus
from ..application.poll_next_request import PollNextRequest
from ..application.submit_agent_reply import SubmitAgentReply
from ..domain.ports import IAuthService


@dataclass(frozen=True, slots=True)
class AgentPollDeps:
    auth: IAuthService
    poll: PollNextRequest


@dataclass(frozen=True, slots=True)
class AgentReplyDeps:
    auth: IAuthService
    submit_reply: SubmitAgentReply


@dataclass(frozen=True, slots=True)
class AgentStatusDeps:
    auth: IAuthService
    get_status: GetTunnelStatus


@dataclass(frozen=True, slots=True)
class PublicTunnelDeps:
    enqueue: EnqueuePublicRequest


@dataclass(frozen=True, slots=True)
class PresentationDeps:
    agent_poll: AgentPollDeps
    agent_reply: AgentReplyDeps
    agent_status: AgentStatusDeps
    public_tunnel: PublicTunnelDeps
