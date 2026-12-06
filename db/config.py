"""Environment-based MongoDB Atlas configuration."""

import os
from dataclasses import dataclass
from urllib.parse import quote_plus

from dotenv import load_dotenv

from db.exceptions import DatabaseConfigError

DEFAULT_DATABASE_NAME = "pakistan_car_prices"
DEFAULT_TIMEOUT_MS = 10000


@dataclass(frozen=True)
class MongoConfig:
    """MongoDB Atlas connection settings."""

    uri: str
    database_name: str
    server_selection_timeout_ms: int = DEFAULT_TIMEOUT_MS
    connect_timeout_ms: int = DEFAULT_TIMEOUT_MS
    socket_timeout_ms: int = DEFAULT_TIMEOUT_MS


def load_mongo_config(load_env_file: bool = True) -> MongoConfig:
    """Load MongoDB configuration from environment variables or .env.

    Supports either:
    - MONGODB_URI (used in GitHub Actions or direct URI setups)
    - MONGO_USER + MONGO_PASS + MONGO_HOST (used in local .env)
    """
    if load_env_file:
        load_dotenv(override=False)

    database_name = os.getenv("MONGODB_DATABASE", "").strip() or DEFAULT_DATABASE_NAME
    direct_uri = os.getenv("MONGODB_URI", "").strip()

    if direct_uri:
        return MongoConfig(uri=direct_uri, database_name=database_name)

    user = os.getenv("MONGO_USER", "").strip()
    password = os.getenv("MONGO_PASS", "").strip()
    host = os.getenv("MONGO_HOST", "").strip()

    missing = [
        name
        for name, val in (
            ("MONGO_USER", user),
            ("MONGO_PASS", password),
            ("MONGO_HOST", host),
        )
        if not val
    ]
    if missing:
        raise DatabaseConfigError(
            "Missing MongoDB configuration. Set MONGODB_URI or all of: "
            + ", ".join(missing)
        )

    encoded_user = quote_plus(user)
    encoded_pass = quote_plus(password)
    clean_host = host.removeprefix("mongodb+srv://").rstrip("/")
    uri = f"mongodb+srv://{encoded_user}:{encoded_pass}@{clean_host}/?retryWrites=true&w=majority"

    return MongoConfig(uri=uri, database_name=database_name)
