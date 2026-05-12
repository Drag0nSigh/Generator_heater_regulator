from __future__ import annotations

from fastapi import FastAPI

from .agent_router import register_agent_routes
from .deps import PresentationDeps
from .public_routes import register_public_tunnel_routes


def build_app(deps: PresentationDeps) -> FastAPI:
    app = FastAPI(title="ESP32 Tunnel Agent", docs_url=None, redoc_url=None)
    register_agent_routes(
        app,
        deps.agent_poll,
        deps.agent_reply,
        deps.agent_status,
    )
    register_public_tunnel_routes(app, deps.public_tunnel)
    return app
