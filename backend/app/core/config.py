from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

backend_dir = Path(__file__).resolve().parents[2]
load_dotenv(backend_dir / ".env")


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    database_url: str
    supabase_jwt_secret: str
    environment: str
    debug: bool


def get_settings() -> Settings:
    database_url = os.getenv("DATABASE_URL", "").strip()
    supabase_jwt_secret = os.getenv("SUPABASE_JWT_SECRET", "").strip()
    environment = os.getenv("ENVIRONMENT", "development").strip() or "development"
    debug = _parse_bool(os.getenv("DEBUG"), default=False)

    return Settings(
        database_url=database_url,
        supabase_jwt_secret=supabase_jwt_secret,
        environment=environment,
        debug=debug,
    )


settings = get_settings()

