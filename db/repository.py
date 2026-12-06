"""MongoDB repository operations for cars, price_history, and scrape_runs."""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pymongo import ASCENDING, DESCENDING
from pymongo.database import Database
from pymongo.errors import PyMongoError

from db.exceptions import DatabaseWriteError
from scraper.normalizer import NormalizedCarRecord

logger = logging.getLogger(__name__)

CARS_COLLECTION = "cars"
PRICE_HISTORY_COLLECTION = "price_history"
SCRAPE_RUNS_COLLECTION = "scrape_runs"

_COMPARABLE_FIELDS = (
    "brand",
    "model",
    "engine",
    "transmission",
    "price_pkr",
    "price_display",
    "segment",
    "source_url",
)


def ensure_indexes(db: Database) -> None:
    """Create required indexes on cars, price_history, and scrape_runs."""
    try:
        cars = db[CARS_COLLECTION]
        cars.create_index([("car_id", ASCENDING)], unique=True, name="idx_car_id_unique")
        cars.create_index([("brand", ASCENDING)], name="idx_cars_brand")
        cars.create_index([("segment", ASCENDING)], name="idx_cars_segment")
        cars.create_index([("price_pkr", ASCENDING)], name="idx_cars_price_pkr")

        history = db[PRICE_HISTORY_COLLECTION]
        history.create_index(
            [("car_id", ASCENDING), ("changed_at", DESCENDING)],
            name="idx_history_car_changed",
        )
        history.create_index([("changed_at", DESCENDING)], name="idx_history_changed_at")

        runs = db[SCRAPE_RUNS_COLLECTION]
        runs.create_index([("started_at", DESCENDING)], name="idx_runs_started_at")
    except PyMongoError as exc:
        raise DatabaseWriteError(f"Failed to create MongoDB indexes: {exc}") from exc


def upsert_cars(
    db: Database,
    records: List[NormalizedCarRecord],
    source_url: str,
    run_timestamp: Optional[datetime] = None,
    record_price_history: bool = True,
) -> Dict[str, int]:
    """Upsert validated car records into MongoDB without deleting existing records.

    Records a price_history entry ONLY when an existing car's price_pkr changes.
    """
    if not records:
        raise ValueError("records must not be empty")

    now = run_timestamp or datetime.now(timezone.utc)
    cars = db[CARS_COLLECTION]
    history = db[PRICE_HISTORY_COLLECTION]

    inserted = 0
    updated = 0
    unchanged = 0
    price_changes = 0

    try:
        for record in records:
            car_id = record["car_id"]
            existing = cars.find_one({"car_id": car_id})

            if existing is None:
                doc = {
                    **record,
                    "source_url": source_url,
                    "first_seen_at": now,
                    "last_seen_at": now,
                    "last_updated_at": now,
                }
                cars.insert_one(doc)
                inserted += 1
                continue

            previous_price = existing.get("price_pkr")
            new_price = record["price_pkr"]

            if record_price_history and previous_price != new_price:
                history.insert_one(
                    {
                        "car_id": car_id,
                        "brand": record["brand"],
                        "model": record["model"],
                        "previous_price_pkr": previous_price,
                        "new_price_pkr": new_price,
                        "changed_at": now,
                        "source_url": source_url,
                    }
                )
                price_changes += 1

            candidate_fields = {**record, "source_url": source_url}
            has_changes = any(
                existing.get(field) != candidate_fields.get(field)
                for field in _COMPARABLE_FIELDS
            )

            if has_changes:
                cars.update_one(
                    {"car_id": car_id},
                    {
                        "$set": {
                            **candidate_fields,
                            "last_seen_at": now,
                            "last_updated_at": now,
                        }
                    },
                )
                updated += 1
            else:
                cars.update_one(
                    {"car_id": car_id},
                    {"$set": {"last_seen_at": now}},
                )
                unchanged += 1

    except PyMongoError as exc:
        raise DatabaseWriteError(f"Failed during car upsert operation: {exc}") from exc

    summary = {
        "inserted": inserted,
        "updated": updated,
        "unchanged": unchanged,
        "price_changes": price_changes,
    }
    logger.info("MongoDB upsert summary: %s", summary)
    return summary


def record_scrape_run(
    db: Database,
    status: str,
    started_at: datetime,
    finished_at: datetime,
    source_url: str,
    scrape_stats: Optional[Dict[str, int]] = None,
    db_stats: Optional[Dict[str, int]] = None,
    error_message: Optional[str] = None,
) -> None:
    """Record the outcome of a scraping execution in scrape_runs."""
    doc: Dict[str, Any] = {
        "status": status,
        "started_at": started_at,
        "finished_at": finished_at,
        "source_url": source_url,
        "scrape_stats": scrape_stats or {},
        "db_stats": db_stats or {},
        "error_message": error_message,
    }
    try:
        db[SCRAPE_RUNS_COLLECTION].insert_one(doc)
    except PyMongoError as exc:
        raise DatabaseWriteError(f"Failed to record scrape run: {exc}") from exc
