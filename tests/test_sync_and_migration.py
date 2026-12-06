"""Tests for sync pipeline failure protection and initial JSON migration."""

import json
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
from unittest.mock import patch

import pytest

from db.config import MongoConfig
from db.migrate_initial import load_and_validate_json, migrate_json_to_mongo
from db.repository import CARS_COLLECTION, SCRAPE_RUNS_COLLECTION
from db.sync_pipeline import run_sync_pipeline
from scraper.exceptions import TableNotFoundError, ValidationError
from tests.test_db_repository import InMemoryDatabase


def _make_fake_conn_manager(db: InMemoryDatabase):
    @contextmanager
    def _manager(_config: MongoConfig) -> Iterator[InMemoryDatabase]:
        yield db

    return _manager


def test_sync_pipeline_end_to_end_and_safe_rerun(sample_html: str) -> None:
    db = InMemoryDatabase()
    cfg = MongoConfig(uri="mongodb://localhost:27017", database_name="test_db")

    with (
        patch("db.sync_pipeline.MongoConnectionManager", _make_fake_conn_manager(db)),
        patch("db.sync_pipeline.fetch_html", return_value=sample_html),
    ):
        res1 = run_sync_pipeline(config=cfg)
        res2 = run_sync_pipeline(config=cfg)

    assert res1["db_stats"] == {
        "inserted": 3,
        "updated": 0,
        "unchanged": 0,
        "price_changes": 0,
    }
    assert res2["db_stats"] == {
        "inserted": 0,
        "updated": 0,
        "unchanged": 3,
        "price_changes": 0,
    }
    assert db[CARS_COLLECTION].count_documents({}) == 3
    assert db[SCRAPE_RUNS_COLLECTION].count_documents({"status": "success"}) == 2


def test_sync_pipeline_preserves_existing_data_on_scrape_failure(sample_html: str) -> None:
    db = InMemoryDatabase()
    cfg = MongoConfig(uri="mongodb://localhost:27017", database_name="test_db")

    with (
        patch("db.sync_pipeline.MongoConnectionManager", _make_fake_conn_manager(db)),
        patch("db.sync_pipeline.fetch_html", return_value=sample_html),
    ):
        run_sync_pipeline(config=cfg)

    assert db[CARS_COLLECTION].count_documents({}) == 3

    # Simulate an HTML layout change / missing table on next run.
    with (
        patch("db.sync_pipeline.MongoConnectionManager", _make_fake_conn_manager(db)),
        patch("db.sync_pipeline.fetch_html", return_value="<html><body>Empty</body></html>"),
    ):
        with pytest.raises(TableNotFoundError):
            run_sync_pipeline(config=cfg)

    # Existing valid records must still be intact, and failure must be logged.
    assert db[CARS_COLLECTION].count_documents({}) == 3
    assert db[SCRAPE_RUNS_COLLECTION].count_documents({"status": "failed"}) == 1


def test_load_and_validate_json_rejects_invalid_payload(tmp_path: Path) -> None:
    bad_file = tmp_path / "bad.json"
    bad_file.write_text(json.dumps({"records": []}), encoding="utf-8")

    with pytest.raises(ValidationError, match="non-empty"):
        load_and_validate_json(bad_file)


def test_migrate_json_to_mongo_success(tmp_path: Path) -> None:
    db = InMemoryDatabase()
    cfg = MongoConfig(uri="mongodb://localhost:27017", database_name="test_db")
    json_file = tmp_path / "cars.json"
    json_file.write_text(
        json.dumps(
            {
                "source_url": "https://example.com",
                "records": [
                    {
                        "car_id": "toyota-yaris-1-5l-cvt",
                        "brand": "Toyota",
                        "model": "Yaris",
                        "engine": "1.5L",
                        "transmission": "CVT",
                        "price_pkr": 4900000,
                        "price_display": "Rs. 4,900,000",
                        "segment": "Entry Sedan",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    with patch("db.migrate_initial.MongoConnectionManager", _make_fake_conn_manager(db)):
        result = migrate_json_to_mongo(json_path=json_file, config=cfg)

    assert result["json_record_count"] == 1
    assert result["db_total_cars"] == 1
    assert result["inserted"] == 1
