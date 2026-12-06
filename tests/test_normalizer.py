"""Tests for data normalization and price parsing."""

import pytest

from scraper.normalizer import build_car_id, clean_text, normalize_row, parse_price_pkr


def test_clean_text_collapses_whitespace() -> None:
    assert clean_text("  Toyota   Yaris \n ") == "Toyota Yaris"
    assert clean_text(None) == ""


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Rs. 4,900,000", 4900000),
        ("Rs 6,500,000", 6500000),
        ("PKR 14,500,000", 14500000),
        ("4900000", 4900000),
        ("Rs. 5,500,000 - 6,200,000", None),
        ("N/A", None),
        ("Rs. 0", None),
        ("", None),
    ],
)
def test_parse_price_pkr(raw: str, expected: int | None) -> None:
    assert parse_price_pkr(raw) == expected


def test_build_car_id_is_deterministic_and_slugified() -> None:
    car_id = build_car_id("Honda", "Civic", "1.5L Turbo", "CVT")
    assert car_id == "honda-civic-1-5l-turbo-cvt"


def test_normalize_row_success() -> None:
    record = normalize_row(
        {
            "Brand": " Toyota ",
            "Model": " Yaris ",
            "Engine": " 1.5L ",
            "Transmission": " CVT ",
            "Price": " Rs.  4,900,000 ",
            "Segment": " Entry Sedan ",
        }
    )
    assert record == {
        "car_id": "toyota-yaris-1-5l-cvt",
        "brand": "Toyota",
        "model": "Yaris",
        "engine": "1.5L",
        "transmission": "CVT",
        "price_pkr": 4900000,
        "price_display": "Rs. 4,900,000",
        "segment": "Entry Sedan",
    }


def test_normalize_row_rejects_missing_field() -> None:
    assert (
        normalize_row(
            {
                "Brand": "Toyota",
                "Model": "",
                "Engine": "1.5L",
                "Transmission": "CVT",
                "Price": "Rs. 4,900,000",
                "Segment": "Entry Sedan",
            }
        )
        is None
    )
