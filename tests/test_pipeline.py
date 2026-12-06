"""End-to-end mocked pipeline tests."""

import json
from pathlib import Path
from unittest.mock import patch

from scraper.pipeline import run_scraper


def test_run_scraper_end_to_end_mocked(sample_html: str, tmp_path: Path) -> None:
    output_file = tmp_path / "cars.json"

    with patch("scraper.pipeline.fetch_html", return_value=sample_html):
        payload = run_scraper(
            url="https://www.pricedata.pk/automotive/car-prices-in-pakistan",
            output_path=output_file,
        )

    assert payload["record_count"] == 3
    assert payload["section"] == "New Car Prices in Pakistan 2026"
    assert "scraped_at" in payload
    assert output_file.exists()

    written = json.loads(output_file.read_text(encoding="utf-8"))
    assert written["record_count"] == 3
    assert written["records"][0]["price_pkr"] == 4900000
