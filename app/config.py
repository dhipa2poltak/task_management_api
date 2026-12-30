import os
from pathlib import Path
from dotenv import load_dotenv


# Load .env from project root (parents[1] from app/config.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


def get_env(
    key: str,
    default=None,
    required: bool = False,
    cast_type: type = str,
):
    """Get environment variable with optional casting and required check.

    If the variable is not set, ``default`` is returned as-is (no casting),
    so typed defaults (e.g. ``int``) keep their type. When set, the value is
    cast with ``cast_type``.
    """
    raw = os.getenv(key)
    if raw is None or raw == "":
        if required:
            raise RuntimeError(f"Environment variable {key} is required but not set")
        return default
    try:
        return cast_type(raw)
    except (ValueError, TypeError):
        return raw


class Settings:
    """Application settings loaded from environment variables."""

    DATABASE_URL: str = get_env("DATABASE_URL", "sqlite:///./task_management.db", required=False)
    SECRET_KEY: str = get_env("SECRET_KEY", required=True)
    ALGORITHM: str = get_env("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = get_env("ACCESS_TOKEN_EXPIRE_MINUTES", 30, cast_type=int, required=False)
    REFRESH_TOKEN_EXPIRE_DAYS: int = get_env("REFRESH_TOKEN_EXPIRE_DAYS", 7, cast_type=int, required=False)
    APP_NAME: str = get_env("APP_NAME", "Task Management API")
    APP_VERSION: str = get_env("APP_VERSION", "0.1.0")
    DEBUG: bool = get_env("DEBUG", "true").lower() == "true"


# Singleton instance
settings = Settings()