from __future__ import annotations

from fastapi import APIRouter, FastAPI, Header, Response

from ..application.dtos import AgentReplyCommand
from .auth import verify
from .deps import AgentPollDeps, AgentReplyDeps, AgentStatusDeps
from .mappers import polled_request_from_pending, status_payload_from_snapshot
from .schemas import PolledRequest, StatusPayload


def register_agent_routes(
    app: FastAPI,
    poll_deps: AgentPollDeps,
    reply_deps: AgentReplyDeps,
    status_deps: AgentStatusDeps,
) -> None:
    router = APIRouter(prefix="/agent")

    @router.get("/poll", response_model=PolledRequest, responses={204: {}})
    async def poll(
        wait: int = 25,
        authorization: str | None = Header(None),
        x_device_id: str | None = Header(None),
    ):
        verify(poll_deps.auth, authorization, x_device_id)
        pending = await poll_deps.poll.execute(wait)
        if pending is None:
            return Response(status_code=204)
        return polled_request_from_pending(pending)

    @router.post("/reply/{req_id}", status_code=204)
    async def reply(
        req_id: str,
        payload: AgentReplyCommand,
        authorization: str | None = Header(None),
        x_device_id: str | None = Header(None),
    ):
        verify(reply_deps.auth, authorization, x_device_id)
        reply_deps.submit_reply.execute(req_id, payload)
        return Response(status_code=204)

    @router.get("/status", response_model=StatusPayload)
    async def status_endpoint(authorization: str | None = Header(None)):
        verify(status_deps.auth, authorization, None)
        snap = status_deps.get_status.execute()
        return status_payload_from_snapshot(snap)

    app.include_router(router)