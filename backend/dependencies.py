"""FastAPI dependencies for MongoDB connection lifecycle and injection."""

import logging
from typing import Optional

from fastapi import Request
from pymongo import MongoClient
from pymongo.database import Database

from db.config import MongoConfig, load_mongo_config
from db.connection import create_mongo_client, verify_connection

logger = logging.getLogger(__name__)


def init_mongo_state(app_state: object, config: Optional[MongoConfig] = None) -> None:
    """Initialize MongoClient on FastAPI app.state."""
    mongo_config = config or load_mongo_config()
    client = create_mongo_client(mongo_config)
    verify_connection(client)
    setattr(app_state, "mongo_config", mongo_config)
    setattr(app_state, "mongo_client", client)
    logger.info("FastAPI connected to MongoDB database '%s'", mongo_config.database_name)


def close_mongo_state(app_state: object) -> None:
    """Close MongoClient stored on FastAPI app.state."""
    client: Optional[MongoClient] = getattr(app_state, "mongo_client", None)
    if client is not None:
        client.close()
        setattr(app_state, "mongo_client", None)
        logger.info("FastAPI closed MongoDB connection")


def get_database(request: Request) -> Database:
    """Dependency returning the active MongoDB Database instance."""
    client: Optional[MongoClient] = getattr(request.app.state, "mongo_client", None)
    config: Optional[MongoConfig] = getattr(request.app.state, "mongo_config", None)

    if client is None or config is None:
        # Lazy initialization fallback (useful in serverless environments).
        init_mongo_state(request.app.state)
        client = getattr(request.app.state, "mongo_client")
        config = getattr(request.app.state, "mongo_config")

    return client[config.database_name]
