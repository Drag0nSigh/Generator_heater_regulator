from __future__ import annotations


class TunnelError(Exception):
    """Общая ошибка туннеля."""


class AuthError(TunnelError):
    """Токен не тот или заголовка нет."""


class BadDeviceError(TunnelError):
    """X-Device-Id не наш."""


class TunnelTimeout(TunnelError):
    """Устройство не ответило по таймауту."""


class BodyTooLarge(TunnelError):
    """Ответ устройства слишком большой."""
