from __future__ import annotations

import secrets

from ..domain.exceptions import AuthError, BadDeviceError
from ..domain.ports import IAuthService


class StaticTokenAuth(IAuthService):
    _BEARER_PREFIX = "Bearer "

    def __init__(self, device_token: str, expected_device_id: str) -> None:
        if not device_token:
            raise ValueError("device_token must not be empty")
        self._device_token = device_token
        self._expected_device_id = expected_device_id

    def verify_token(self, authorization_header: str | None) -> None:
        if not authorization_header or not authorization_header.startswith(
            self._BEARER_PREFIX
        ):
            raise AuthError("missing or malformed Authorization header")
        provided = authorization_header[len(self._BEARER_PREFIX) :]
        if not secrets.compare_digest(provided, self._device_token):
            raise AuthError("bad token")

    def verify_device(self, device_id_header: str | None) -> None:
        if device_id_header is None:
            return
        if device_id_header != self._expected_device_id:
            raise BadDeviceError("unknown device id")
