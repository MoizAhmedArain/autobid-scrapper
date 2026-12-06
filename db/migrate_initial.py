"""Initial data migration from Phase 1 JSON output into MongoDB Atlas."""

import argparse
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from db.config import MongoConfig, load_mongo_config
from db.connection import MongoConnectionManager
from db.repository import CARS_COLLECTION, ensure_indexes, upsert_cars
from scraper.config import SOURCE_URL
from scraper.exceptions import ValidationError
from scraper.normalizer import NormalizedCarRecord

logger = logging.getLogger(__name__)

DEFAULT_JSON_PATH = Path("output/new_car_prices_2026.json")
_REQUIRED_RECORD_KEYS = (
    "car_id",
    "brand",
    "model",
    "engine",
    "transmission",
    "price_pkr",
    "price_display",
    "segment",
)


def load_and_validate_json(json_path: Path) -> Dict[str, Any]:
    """Read and validate the Phase 1 JSON payload before importing."""
    if not json_path.exists():
        raise FileNotFoundError(f"JSON input file not found: {json_path}")

    with json_path.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)

    if not isinstance(payload, dict):
        raise ValidationError("JSON payload must be an object.")

    records = payload.get("records")
    if not isinstance(records, list) or not records:
        raise ValidationError("JSON payload must contain a non-empty 'records' list.")

    seen_ids: set[str] = set()
    validated_records: List[NormalizedCarRecord] = []

    for idx, item in enumerate(records, start=1):
        if not isinstance(item, dict):
            raise ValidationError(f"Record {idx} is not an object.")

        missing = [k for k in _REQUIRED_RECORD_KEYS if not item.get(k)]
        if missing:
            raise ValidationError(f"Record {idx} missing required fields: {missing}")

        price_pkr = item["price_pkr"]
        if not isinstance(price_pkr, int) or price_pkr <= 0:
            raise ValidationError(f"Record {idx} has invalid price_pkr: {price_pkr}")

        car_id = str(item["car_id"]).strip()
        if car_id in seen_ids:
            raise ValidationError(f"Duplicate car_id '{car_id}' in JSON input.")
        seen_ids.add(car_id)

        validated_records.append(
            NormalizedCarRecord(
                car_id=car_id,
                brand=str(item["brand"]).strip(),
                model=str(item["model"]).strip(),
                engine=str(item["engine"]).strip(),
                transmission=str(item["transmission"]).strip(),
                price_pkr=price_pkr,
                price_display=str(item["price_display"]).strip(),
                segment=str(item["segment"]).strip(),
            )
        )

    return {
        "source_url": str(payload.get("source_url") or SOURCE_URL),
        "records": validated_records,
    }


def migrate_json_to_mongo(
    json_path: Path = DEFAULT_JSON_PATH,
    config: Optional[MongoConfig] = None,
) -> Dict[str, Any]:
    """Import validated Phase 1 JSON records into MongoDB using upserts."""
    validated = load_and_validate_json(json_path)
    records: List[NormalizedCarRecord] = validated["records"]
    source_url: str = validated["source_url"]

    mongo_config = config or load_mongo_config()
    run_ts = datetime.now(timezone.utc)

    with MongoConnectionManager(mongo_config) as db:
        ensure_indexes(db)
        db_stats = upsert_cars(
            db=db,
            records=records,
            source_url=source_url,
            run_timestamp=run_ts,
            record_price_history=True,
        )
        total_in_db = db[CARS_COLLECTION].count_documents({})

    return {
        "json_record_count": len(records),
        "db_total_cars": total_in_db,
        **db_stats,
    }


def main() -> None:
    """CLI entry point for initial JSON-to-MongoDB migration."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    parser = argparse.ArgumentParser(
        description="Import Phase 1 JSON output into MongoDB Atlas"
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_JSON_PATH,
        help="Path to the Phase 1 JSON file",
    )
    args = parser.parse_args()

    result = migrate_json_to_mongo(json_path=args.input)
    print(f"Initial migration complete: {result}")


if __name__ == "__main__":
    main()
