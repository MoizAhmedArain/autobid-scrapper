"""End-to-end Phase 1 scraping pipeline and CLI entry point."""

import argparse
import logging
from pathlib import Path
from typing import Any, Dict, Optional

from scraper.config import SOURCE_URL
from scraper.exporter import build_payload, save_json
from scraper.fetcher import fetch_html
from scraper.parser import extract_new_car_rows
from scraper.validator import validate_and_deduplicate

DEFAULT_OUTPUT_PATH = Path("output/new_car_prices_2026.json")


def run_scraper(
    url: str = SOURCE_URL,
    output_path: Optional[Path] = DEFAULT_OUTPUT_PATH,
) -> Dict[str, Any]:
    """Run fetch -> parse -> normalize/validate -> export for New Car Prices 2026."""
    html = fetch_html(url=url)
    raw_rows = extract_new_car_rows(html)
    records, stats = validate_and_deduplicate(raw_rows)
    payload = build_payload(records=records, stats=stats, source_url=url)

    if output_path is not None:
        save_json(payload, output_path)

    return payload


def main() -> None:
    """CLI entry point for running the Phase 1 scraper."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    parser = argparse.ArgumentParser(
        description="Scrape 'New Car Prices in Pakistan 2026' from PriceData.pk"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help="Path to write the extracted JSON output",
    )
    args = parser.parse_args()

    payload = run_scraper(output_path=args.output)
    print(
        f"Scraped {payload['record_count']} records from '{payload['section']}' "
        f"into {args.output}"
    )


if __name__ == "__main__":
    main()
