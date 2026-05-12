from __future__ import annotations

from collections.abc import Iterable, Mapping

_HOP_BY_HOP_RESPONSE = frozenset(
    {
        "transfer-encoding",
        "content-length",
        "connection",
        "keep-alive",
        "proxy-authenticate",
        "proxy-authorization",
        "te",
        "trailers",
        "upgrade",
    }
)

_INBOUND_PUBLIC_STRIP = frozenset(
    {"host", "content-length", "authorization", "cookie"}
)


def sanitize_inbound_public_proxy_headers(
    header_items: Iterable[tuple[str, str]],
) -> dict[str, str]:
    """Заголовки входящего публичного запроса перед передачей в туннель."""
    return {
        k: v
        for k, v in header_items
        if k.lower() not in _INBOUND_PUBLIC_STRIP
    }


def strip_hop_by_hop_response_headers(headers: Mapping[str, str]) -> dict[str, str]:
    """Заголовки ответа устройства перед отдачей публичному клиенту."""
    return {
        k: v
        for k, v in headers.items()
        if k.lower() not in _HOP_BY_HOP_RESPONSE
    }
