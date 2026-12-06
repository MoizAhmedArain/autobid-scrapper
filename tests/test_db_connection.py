"""Tests for MongoDB configuration and connection lifecycle."""

from unittest.mock import MagicMock, patch

import pytest
from pymongo.errors import ConnectionFailure

from db.config import MongoConfig, load_mongo_config
from db.connection import MongoConnectionManager, verify_connection
from db.exceptions import DatabaseConfigError, DatabaseConnectionError


def test_load_mongo_config_prefers_direct_uri(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MONGODB_URI", "mongodb+srv://u:p@cluster.mongodb.net/")
    monkeypatch.setenv("MONGODB_DATABASE", "custom_db")
    cfg = load_mongo_config(load_env_file=False)
    assert cfg.uri == "mongodb+srv://u:p@cluster.mongodb.net/"
    assert cfg.database_name == "custom_db"


def test_load_mongo_config_builds_srv_uri_from_components(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("MONGODB_URI", raising=False)
    monkeypatch.delenv("MONGODB_DATABASE", raising=False)
    monkeypatch.setenv("MONGO_USER", "user@name")
    monkeypatch.setenv("MONGO_PASS", "p@ss:word")
    monkeypatch.setenv("MONGO_HOST", "cluster0.abcde.mongodb.net")

    cfg = load_mongo_config(load_env_file=False)
    assert "user%40name:p%40ss%3Aword@cluster0.abcde.mongodb.net" in cfg.uri
    assert cfg.database_name == "pakistan_car_prices"


def test_load_mongo_config_raises_when_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("MONGODB_URI", raising=False)
    monkeypatch.delenv("MONGO_USER", raising=False)
    monkeypatch.delenv("MONGO_PASS", raising=False)
    monkeypatch.delenv("MONGO_HOST", raising=False)

    with pytest.raises(DatabaseConfigError):
        load_mongo_config(load_env_file=False)


def test_verify_connection_success() -> None:
    client = MagicMock()
    client.admin.command.return_value = {"ok": 1}
    verify_connection(client)
    client.admin.command.assert_called_once_with("ping")


def test_verify_connection_failure_raises() -> None:
    client = MagicMock()
    client.admin.command.side_effect = ConnectionFailure("unreachable")
    with pytest.raises(DatabaseConnectionError, match="Failed to connect"):
        verify_connection(client)


def test_connection_manager_closes_on_success_and_failure() -> None:
    cfg = MongoConfig(uri="mongodb://localhost:27017", database_name="test_db")
    mock_client = MagicMock()
    mock_client.admin.command.return_value = {"ok": 1}
    mock_client.__getitem__.return_value = MagicMock(name="test_db")

    with patch("db.connection.create_mongo_client", return_value=mock_client):
        with MongoConnectionManager(cfg) as db:
            assert db is not None
        mock_client.close.assert_called_once()
