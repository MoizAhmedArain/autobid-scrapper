"""Environment-based configuration for the FastAPI application."""

import os
from dataclasses import dataclass
from typing import List

from dotenv import load_dotenv

APP_TITLE = "Pakistan New Car Prices API"
APP_DESCRIPTION = (
    "REST API serving verified 'New Car Prices in Pakistan 2026' data from MongoDB Atlas."
)
APP_VERSION = "1.0.0"

DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


@dataclass(frozen=True)
class ApiSettings:
    """Runtime settings for FastAPI."""

    cors_origins: List[str]


def load_api_settings(load_env_file: bool = True) -> ApiSettings:
    """Load API settings from environment variables."""
    if load_env_file:
        load_dotenv(override=False)

    raw_origins = os.getenv("CORS_ORIGINS", "").strip()
    if raw_origins:
        origins = [origin.strip().rstrip("/") for origin in raw_origins.split(",") if origin.strip()]
    else:
        origins = list(DEFAULT_CORS_ORIGINS)

    return ApiSettings(cors_origins=origins)
