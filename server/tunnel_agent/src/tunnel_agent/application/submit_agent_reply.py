from __future__ import annotations

from .deliver_reply import DeliverReply
from .dtos import AgentReplyCommand


class SubmitAgentReply:
    def __init__(self, deliver: DeliverReply) -> None:
        self._deliver = deliver

    def execute(self, request_id: str, command: AgentReplyCommand) -> bool:
        return self._deliver.execute(request_id, command.as_reply_envelope())
