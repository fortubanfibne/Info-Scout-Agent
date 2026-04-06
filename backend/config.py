"""
HawkFeedAI — Configuration Management
Loads settings from .env file and environment variables.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # --- DeepSeek API ---
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    # --- Database ---
    database_url: str = "sqlite+aiosqlite:///./hawkfeed.db"

    # --- Server ---
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    # --- Scheduler ---
    schedule_hour: int = 8
    schedule_minute: int = 0

    # --- Push: Feishu ---
    feishu_webhook_url: str = ""

    # --- Push: Email (Resend) ---
    resend_api_key: str = ""
    email_from: str = "daily@hawkfeed.ai"
    email_to: str = ""

    # --- Scraper ---
    scraper_timeout: int = 30  # seconds
    max_items_per_source: int = 20

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()
