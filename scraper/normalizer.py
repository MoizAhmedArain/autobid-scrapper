"""Data normalization utilities for extracted car price records."""

import re
from typing import Dict, Optional, TypedDict

_WHITESPACE_RE = re.compile(r"\s+")
_CURRENCY_PREFIX_RE = re.compile(r"^(?:rs\.?|pkr|₨)\s*", re.IGNORECASE)
_SLUG_INVALID_RE = re.compile(r"[^a-z0-9]+")


class NormalizedCarRecord(TypedDict):
    """Normalized representation of a single new car price record."""

    car_id: str
    brand: str
    model: str
    engine: str
    transmission: str
    price_pkr: int
    price_display: str
    segment: str


def clean_text(value: Optional[str]) -> str:
    """Collapse internal whitespace and strip leading/trailing whitespace."""
    if value is None:
        return ""
    return _WHITESPACE_RE.sub(" ", str(value)).strip()


def parse_price_pkr(raw_price: Optional[str]) -> Optional[int]:
    """Parse a displayed PKR price string (e.g. 'Rs. 4,900,000') into an integer.

    Returns None if the price is missing, non-numeric, a range, or non-positive.
    """
    cleaned = clean_text(raw_price)
    if not cleaned:
        return None

    without_currency = _CURRENCY_PREFIX_RE.sub("", cleaned).strip()
    without_commas = without_currency.replace(",", "").replace(" ", "")

    if not without_commas.isdigit():
        return None

    amount = int(without_commas)
    return amount if amount > 0 else None


def build_car_id(brand: str, model: str, engine: str, transmission: str) -> str:
    """Build a deterministic, URL-safe identifier from core car attributes."""
    raw = f"{brand} {model} {engine} {transmission}".lower()
    slug = _SLUG_INVALID_RE.sub("-", raw).strip("-")
    return slug


def normalize_row(raw_row: Dict[str, str]) -> Optional[NormalizedCarRecord]:
    """Normalize a raw extracted row into a structured record.

    Returns None if any required field is empty or the price cannot be parsed.
    """
    brand = clean_text(raw_row.get("Brand"))
    model = clean_text(raw_row.get("Model"))
    engine = clean_text(raw_row.get("Engine"))
    transmission = clean_text(raw_row.get("Transmission"))
    price_display = clean_text(raw_row.get("Price"))
    segment = clean_text(raw_row.get("Segment"))

    if not all([brand, model, engine, transmission, price_display, segment]):
        return None

    price_pkr = parse_price_pkr(price_display)
    if price_pkr is None:
        return None

    return NormalizedCarRecord(
        car_id=build_car_id(brand, model, engine, transmission),
        brand=brand,
        model=model,
        engine=engine,
        transmission=transmission,
        price_pkr=price_pkr,
        price_display=price_display,
        segment=segment,
    )
