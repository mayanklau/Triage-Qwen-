from __future__ import annotations

import os
from dataclasses import dataclass


def _csv_env(name: str, default: str = "") -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Qwen Cyber Triage Agent")
    app_version: str = os.getenv("APP_VERSION", "0.1.0")
    environment: str = os.getenv("APP_ENV", "development")
    host: str = os.getenv("HOST", "127.0.0.1")
    port: int = int(os.getenv("PORT", "8000"))
    log_level: str = os.getenv("LOG_LEVEL", "info")
    allowed_origins: list[str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        origins = _csv_env("ALLOWED_ORIGINS")
        if not origins and self.environment == "development":
            origins = ["http://127.0.0.1:8000", "http://localhost:8000"]
        object.__setattr__(self, "allowed_origins", origins)

    @property
    def qwen_enabled(self) -> bool:
        return bool(os.getenv("QWEN_BASE_URL"))


def load_settings() -> Settings:
    return Settings()
