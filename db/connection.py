"""MongoDB Atlas client creation, validation, and lifecycle management."""

import logging
from types import TracebackType
from typing import Optional, Type

from pymongo import MongoClient
from pymongo.database import Database
from pymongo.errors import PyMongoError

from db.config import MongoConfig
from db.exceptions import DatabaseConnectionError

logger = logging.getLogger(__name__)


def create_mongo_client(config: MongoConfig) -> MongoClient:
    """Create a configured MongoClient with explicit timeouts."""
    return MongoClient(
        config.uri,
        serverSelectionTimeoutMS=config.server_selection_timeout_ms,
        connectTimeoutMS=config.connect_timeout_ms,
        socketTimeoutMS=config.socket_timeout_ms,
    )


def verify_connection(client: MongoClient) -> None:
    """Verify MongoDB Atlas connectivity using a ping command."""
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        raise DatabaseConnectionError(
            f"Failed to connect to MongoDB Atlas: {exc}"
        ) from exc


class MongoConnectionManager:
    """Context manager for safe MongoClient lifecycle management."""

    def __init__(self, config: MongoConfig) -> None:
        self._config = config
        self._client: Optional[MongoClient] = None

    def __enter__(self) -> Database:
        self._client = create_mongo_client(self._config)
        try:
            verify_connection(self._client)
        except Exception:
            self._client.close()
            self._client = None
            raise
        logger.info(
            "Connected to MongoDB database '%s'", self._config.database_name
        )
        return self._client[self._config.database_name]

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None
            logger.info("Closed MongoDB connection")
