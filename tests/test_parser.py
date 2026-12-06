"""Tests for HTML parsing and target table isolation."""

import pytest

from scraper.exceptions import SchemaMismatchError, TableNotFoundError
from scraper.parser import extract_new_car_rows


def test_extracts_only_new_car_prices_table(sample_html: str) -> None:
    rows = extract_new_car_rows(sample_html)
    assert len(rows) == 3
    assert rows[0]["Brand"] == "Toyota"
    assert rows[0]["Model"] == "Yaris"
    assert rows[0]["Price"] == "Rs. 4,900,000"
    assert rows[2]["Brand"] == "Suzuki"
    # Ensure Used Car table rows (e.g., Corolla 2023) are not included.
    models = [r["Model"] for r in rows]
    assert "Corolla 2023" not in models


def test_raises_when_target_table_missing() -> None:
    html = "<html><body><h2>Used Car Prices Guide in Pakistan</h2><table></table></body></html>"
    with pytest.raises(TableNotFoundError):
        extract_new_car_rows(html)


def test_raises_on_header_schema_change() -> None:
    html = """
    <html><body>
      <table>
        <caption>New Car Prices in Pakistan 2026</caption>
        <thead><tr><th>Brand</th><th>Model</th><th>Price</th></tr></thead>
        <tbody><tr><td>Toyota</td><td>Yaris</td><td>Rs. 4,900,000</td></tr></tbody>
      </table>
    </body></html>
    """
    with pytest.raises(SchemaMismatchError):
        extract_new_car_rows(html)


def test_raises_on_empty_html() -> None:
    with pytest.raises(TableNotFoundError):
        extract_new_car_rows("   ")
