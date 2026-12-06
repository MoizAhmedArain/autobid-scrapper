"""Tests for record validation and deduplication."""

import pytest

from scraper.exceptions import ValidationError
from scraper.validator import validate_and_deduplicate


def test_validate_and_deduplicate_removes_duplicates_and_invalid_rows() -> None:
    raw_rows = [
        {
            "Brand": "Toyota",
            "Model": "Yaris",
            "Engine": "1.5L",
            "Transmission": "CVT",
            "Price": "Rs. 4,900,000",
            "Segment": "Entry Sedan",
        },
        {
            "Brand": "Toyota",
            "Model": "Yaris",
            "Engine": "1.5L",
            "Transmission": "CVT",
            "Price": "Rs. 4,900,000",
            "Segment": "Entry Sedan",
        },
        {
            "Brand": "Honda",
            "Model": "Civic",
            "Engine": "1.5L Turbo",
            "Transmission": "CVT",
            "Price": "TBD",
            "Segment": "Sedan",
        },
    ]

    records, stats = validate_and_deduplicate(raw_rows)
    assert len(records) == 1
    assert stats == {
        "raw_count": 3,
        "valid_count": 1,
        "skipped_invalid": 1,
        "duplicates_removed": 1,
    }


def test_validate_and_deduplicate_raises_on_empty_input() -> None:
    with pytest.raises(ValidationError, match="No rows"):
        validate_and_deduplicate([])


def test_validate_and_deduplicate_raises_when_all_rows_invalid() -> None:
    with pytest.raises(ValidationError, match="failed validation"):
        validate_and_deduplicate(
            [
                {
                    "Brand": "Toyota",
                    "Model": "Yaris",
                    "Engine": "1.5L",
                    "Transmission": "CVT",
                    "Price": "Invalid",
                    "Segment": "Entry Sedan",
                }
            ]
        )
