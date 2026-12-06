"""Tests for MongoDB repository upserts, duplicate prevention, and price history."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from unittest.mock import MagicMock

import pytest
from pymongo.errors import PyMongoError

from db.exceptions import DatabaseWriteError
from db.repository import (
    CARS_COLLECTION,
    PRICE_HISTORY_COLLECTION,
    ensure_indexes,
    upsert_cars,
)
from scraper.normalizer import NormalizedCarRecord


class InMemoryCollection:
    """Minimal in-memory stand-in for a PyMongo Collection."""

    def __init__(self) -> None:
        self.docs: List[Dict[str, Any]] = []
        self.indexes: List[Dict[str, Any]] = []

    def create_index(self, keys: Any, **kwargs: Any) -> str:
        self.indexes.append({"keys": keys, **kwargs})
        return kwargs.get("name", "idx")

    def find_one(self, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        for doc in self.docs:
            if all(doc.get(k) == v for k, v in query.items()):
                return dict(doc)
        return None

    def insert_one(self, doc: Dict[str, Any]) -> None:
        self.docs.append(dict(doc))

    def update_one(self, query: Dict[str, Any], update: Dict[str, Any]) -> None:
        for doc in self.docs:
            if all(doc.get(k) == v for k, v in query.items()):
                if "$set" in update:
                    doc.update(update["$set"])
                return

    def count_documents(self, query: Dict[str, Any]) -> int:
        return sum(
            1 for doc in self.docs if all(doc.get(k) == v for k, v in query.items())
        )


class InMemoryDatabase:
    """Minimal in-memory stand-in for a PyMongo Database."""

    def __init__(self) -> None:
        self._collections: Dict[str, InMemoryCollection] = {}

    def __getitem__(self, name: str) -> InMemoryCollection:
        if name not in self._collections:
            self._collections[name] = InMemoryCollection()
        return self._collections[name]


def _sample_record(price_pkr: int = 4900000, segment: str = "Entry Sedan") -> NormalizedCarRecord:
    return NormalizedCarRecord(
        car_id="toyota-yaris-1-5l-cvt",
        brand="Toyota",
        model="Yaris",
        engine="1.5L",
        transmission="CVT",
        price_pkr=price_pkr,
        price_display=f"Rs. {price_pkr:,}",
        segment=segment,
    )


def test_ensure_indexes_creates_expected_indexes() -> None:
    db = InMemoryDatabase()
    ensure_indexes(db)  # type: ignore[arg-type]
    car_indexes = [idx["name"] for idx in db[CARS_COLLECTION].indexes]
    assert "idx_car_id_unique" in car_indexes
    assert db[CARS_COLLECTION].indexes[0]["unique"] is True


def test_initial_insert_does_not_create_price_history() -> None:
    db = InMemoryDatabase()
    ts = datetime(2026, 12, 6, tzinfo=timezone.utc)

    stats = upsert_cars(db, [_sample_record()], "https://example.com", run_timestamp=ts)  # type: ignore[arg-type]
    assert stats == {"inserted": 1, "updated": 0, "unchanged": 0, "price_changes": 0}
    assert db[CARS_COLLECTION].count_documents({}) == 1
    assert db[PRICE_HISTORY_COLLECTION].count_documents({}) == 0


def test_rerun_with_unchanged_data_prevents_duplicates_and_history() -> None:
    db = InMemoryDatabase()
    ts1 = datetime(2026, 12, 6, tzinfo=timezone.utc)
    ts2 = datetime(2026, 12, 7, tzinfo=timezone.utc)

    upsert_cars(db, [_sample_record()], "https://example.com", run_timestamp=ts1)  # type: ignore[arg-type]
    stats = upsert_cars(db, [_sample_record()], "https://example.com", run_timestamp=ts2)  # type: ignore[arg-type]

    assert stats == {"inserted": 0, "updated": 0, "unchanged": 1, "price_changes": 0}
    assert db[CARS_COLLECTION].count_documents({}) == 1
    assert db[PRICE_HISTORY_COLLECTION].count_documents({}) == 0
    stored = db[CARS_COLLECTION].find_one({"car_id": "toyota-yaris-1-5l-cvt"})
    assert stored is not None
    assert stored["first_seen_at"] == ts1
    assert stored["last_seen_at"] == ts2


def test_price_change_creates_single_history_entry_and_updates_car() -> None:
    db = InMemoryDatabase()
    ts1 = datetime(2026, 12, 6, tzinfo=timezone.utc)
    ts2 = datetime(2026, 12, 7, tzinfo=timezone.utc)

    upsert_cars(db, [_sample_record(4900000)], "https://example.com", run_timestamp=ts1)  # type: ignore[arg-type]
    stats = upsert_cars(db, [_sample_record(5100000)], "https://example.com", run_timestamp=ts2)  # type: ignore[arg-type]

    assert stats == {"inserted": 0, "updated": 1, "unchanged": 0, "price_changes": 1}
    assert db[PRICE_HISTORY_COLLECTION].count_documents({}) == 1
    history_doc = db[PRICE_HISTORY_COLLECTION].docs[0]
    assert history_doc["previous_price_pkr"] == 4900000
    assert history_doc["new_price_pkr"] == 5100000

    # Rerun at the new price should not create another history entry.
    stats_rerun = upsert_cars(db, [_sample_record(5100000)], "https://example.com", run_timestamp=ts2)  # type: ignore[arg-type]
    assert stats_rerun["price_changes"] == 0
    assert db[PRICE_HISTORY_COLLECTION].count_documents({}) == 1


def test_non_price_field_update_does_not_create_price_history() -> None:
    db = InMemoryDatabase()
    upsert_cars(db, [_sample_record(segment="Entry Sedan")], "https://example.com")  # type: ignore[arg-type]
    stats = upsert_cars(db, [_sample_record(segment="Compact Sedan")], "https://example.com")  # type: ignore[arg-type]

    assert stats == {"inserted": 0, "updated": 1, "unchanged": 0, "price_changes": 0}
    assert db[PRICE_HISTORY_COLLECTION].count_documents({}) == 0


def test_upsert_cars_wraps_pymongo_error() -> None:
    db = MagicMock()
    db[CARS_COLLECTION].find_one.side_effect = PyMongoError("write error")

    with pytest.raises(DatabaseWriteError, match="Failed during car upsert"):
        upsert_cars(db, [_sample_record()], "https://example.com")
