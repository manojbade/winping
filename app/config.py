from __future__ import annotations

import os
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # Core
    APP_NAME: str = "WinPing"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str

    # Database
    DATABASE_URL: str

    # Telnyx
    TELNYX_API_KEY: Optional[str] = None
    TELNYX_PHONE_NUMBER: Optional[str] = None

    # Twilio
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_PHONE_NUMBER: Optional[str] = None

    # SMS provider
    SMS_PROVIDER: str = "twilio"
    BYPASS_SMS: bool = False  # Skip real SMS sending in development

    # Gemini
    GOOGLE_API_KEY: Optional[str] = None

    # Telegram Bot
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    WEBHOOK_URL: Optional[str] = None
    JOB_QUEUE_ENABLED: bool = True

    # Rate limits
    MAX_SPIRAL_REQUESTS_PER_HOUR: int = 5
    MAX_WIN_SUBMISSIONS_PER_DAY: int = 20
    MAX_AI_CLEANINGS_PER_WIN: int = 3

    # Sessions
    SESSION_COOKIE: str = "winping_session"
    SESSION_MAX_AGE_SECONDS: int = 7 * 24 * 60 * 60

    # Scheduler
    SCHEDULER_ENABLED: bool = True

    @property
    def database_url_async(self) -> str:
        # Accept either sync or async SQLAlchemy URL
        if "+asyncpg" in self.DATABASE_URL:
            return self.DATABASE_URL
        if self.DATABASE_URL.startswith("postgresql://"):
            return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)
        return self.DATABASE_URL


settings = Settings()
