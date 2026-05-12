"""python -m tunnel_agent — локальный uvicorn."""
from __future__ import annotations

import os

import uvicorn


def main() -> None:
    uvicorn.run(
        "tunnel_agent.asgi:app",
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "8080")),
        proxy_headers=True,
        forwarded_allow_ips="*",
        access_log=False,
    )


if __name__ == "__main__":
    main()
