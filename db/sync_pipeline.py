"""End-to-end scraper-to-MongoDB synchronization pipeline."""

import argparse
import logging
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from db.config import MongoConfig, load_mongo_config
from db.connection import MongoConnectionManager
from db.repository import ensure_indexes, record_scrape_run, upsert_cars
from scraper.config import SOURCE_URL
from scraper.fetcher import fetch_html
from scraper.parser import extract_new_car_rows
from scraper.validator import validate_and_deduplicate

logger = logging.getLogger(__name__)


def run_sync_pipeline(
    url: str = SOURCE_URL,
    config: Optional[MongoConfig] = None,
) -> Dict[str, Any]:
    """Fetch, parse, validate, and upsert car prices into MongoDB Atlas.

    Preserves existing valid database records if scraping or validation fails.
    """
    started_at = datetime.now(timezone.utc)
    mongo_config = config or load_mongo_config()

    with MongoConnectionManager(mongo_config) as db:
        ensure_indexes(db)
        scrape_stats: Optional[Dict[str, int]] = None
        db_stats: Optional[Dict[str, int]] = None

        try:
            html = fetch_html(url=url)
            raw_rows = extract_new_car_rows(html)
            records, scrape_stats = validate_and_deduplicate(raw_rows)
            db_stats = upsert_cars(
                db=db,
                records=records,
                source_url=url,
                run_timestamp=started_at,
                record_price_history=True,
            )
            finished_at = datetime.now(timezone.utc)
            record_scrape_run(
                db=db,
                status="success",
                started_at=started_at,
                finished_at=finished_at,
                source_url=url,
                scrape_stats=scrape_stats,
                db_stats=db_stats,
            )
            return {
                "status": "success",
                "source_url": url,
                "scrape_stats": scrape_stats,
                "db_stats": db_stats,
            }
        except Exception as exc:
            finished_at = datetime.now(timezone.utc)
            logger.error("Sync pipeline failed: %s", exc)
            try:
                record_scrape_run(
                    db=db,
                    status="failed",
                    started_at=started_at,
                    finished_at=finished_at,
                    source_url=url,
                    scrape_stats=scrape_stats,
                    db_stats=db_stats,
                    error_message=str(exc),
                )
            except Exception as log_exc:
                logger.warning("Could not record failed scrape run: %s", log_exc)
            raise


def main() -> None:
    """CLI entry point for the daily scraper-to-MongoDB sync."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    parser = argparse.ArgumentParser(
        description="Sync 'New Car Prices in Pakistan 2026' into MongoDB Atlas"
    )
    parser.add_argument(
        "--url",
        default=SOURCE_URL,
        help="Target source URL",
    )
    args = parser.parse_args()

    result = run_sync_pipeline(url=args.url)
    print(
        "Sync complete: "
        f"scrape={result['scrape_stats']}, db={result['db_stats']}"
    )


if __name__ == "__main__":
    main()
