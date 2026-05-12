from __future__ import annotations

from functools import cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    device_token: str = Field(min_length=1)
    device_id: str = Field(default="esp32-1", min_length=1)
    max_body_bytes: int = Field(default=65_536, ge=64, le=50_000_000)
    public_timeout_s: float = Field(
        default=30.0,
        ge=0.5,
        le=3600.0,
        alias="PUBLIC_TIMEOUT",
    )
    poll_max_wait_s: float = Field(
        default=30.0,
        ge=1.0,
        le=120.0,
        alias="POLL_MAX_WAIT",
    )

    @field_validator("device_token", mode="before")
    @classmethod
    def strip_token(cls, v: object) -> object:
        if isinstance(v, str):
            return v.strip()
        return v


@cache
def get_settings() -> Settings:
    return Settings()
