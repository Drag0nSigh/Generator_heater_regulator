from __future__ import annotations

from fastapi import HTTPException

from ..domain.exceptions import AuthError, BadDeviceError
from ..domain.ports import IAuthService


def verify(auth: IAuthService, authorization: str | None, device_id: str | None) -> None:
    try:
        auth.verify_token(authorization)
        auth.verify_device(device_id)
    except AuthError as e:
        raise HTTPException(status_code=401, detail=str(e)) from e
    except BadDeviceError as e:
        raise HTTPException(status_code=403, detail=str(e)) from e
