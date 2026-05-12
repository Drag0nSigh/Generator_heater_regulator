from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request, Response

from ..domain.exceptions import TunnelTimeout
from .deps import PublicTunnelDeps
from .http_headers import (
    sanitize_inbound_public_proxy_headers,
    strip_hop_by_hop_response_headers,
)


def register_public_tunnel_routes(app: FastAPI, deps: PublicTunnelDeps) -> None:
    @app.api_route(
        "/{full_path:path}",
        methods=["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"],
    )
    async def public(full_path: str, request: Request):
        body = await request.body()
        headers = sanitize_inbound_public_proxy_headers(request.headers.items())
        try:
            envelope = await deps.enqueue.execute(
                method=request.method,
                path="/" + full_path,
                headers=headers,
                body=body,
            )
        except TunnelTimeout as e:
            raise HTTPException(status_code=504, detail="ESP did not respond") from e
        safe_headers = strip_hop_by_hop_response_headers(envelope.headers)
        return Response(
            content=envelope.body,
            status_code=envelope.status,
            headers=safe_headers,
        )
