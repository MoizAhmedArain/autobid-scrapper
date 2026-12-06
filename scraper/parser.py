"""HTML parser targeting ONLY the 'New Car Prices in Pakistan 2026' table."""

import logging
from typing import Dict, List, Optional

from bs4 import BeautifulSoup, Tag

from scraper.config import (
    EXPECTED_HEADERS,
    TARGET_HEADING_ID,
    TARGET_SECTION_TITLE,
)
from scraper.exceptions import SchemaMismatchError, TableNotFoundError

logger = logging.getLogger(__name__)


def _find_target_table(soup: BeautifulSoup) -> Tag:
    """Locate the exact 'New Car Prices in Pakistan 2026' table element.

    First checks for a table whose <caption> matches the target section title.
    Falls back to locating the <h2 id="new-cars"> (or matching heading text)
    and finding the next sibling container's <table>.
    """
    for caption in soup.find_all("caption"):
        if TARGET_SECTION_TITLE.lower() in caption.get_text(" ", strip=True).lower():
            table = caption.find_parent("table")
            if table is not None:
                return table

    heading: Optional[Tag] = soup.find("h2", id=TARGET_HEADING_ID)
    if heading is None:
        for h2 in soup.find_all("h2"):
            if TARGET_SECTION_TITLE.lower() in h2.get_text(" ", strip=True).lower():
                heading = h2
                break

    if heading is not None:
        next_table = heading.find_next("table")
        if next_table is not None:
            # Ensure we didn't cross into the next <h2> section.
            prev_h2 = next_table.find_previous("h2")
            if prev_h2 == heading:
                return next_table

    raise TableNotFoundError(
        f"Could not locate table for section '{TARGET_SECTION_TITLE}'."
    )


def _extract_headers(table: Tag) -> List[str]:
    """Extract and validate the table column headers."""
    thead = table.find("thead")
    header_row = thead.find("tr") if thead else table.find("tr")
    if header_row is None:
        raise SchemaMismatchError("Target table has no header row.")

    headers = [th.get_text(" ", strip=True) for th in header_row.find_all(["th", "td"])]
    if tuple(headers) != EXPECTED_HEADERS:
        raise SchemaMismatchError(
            f"Unexpected table headers: got {headers}, expected {list(EXPECTED_HEADERS)}."
        )
    return headers


def extract_new_car_rows(html: str) -> List[Dict[str, str]]:
    """Extract raw car price rows from the 'New Car Prices in Pakistan 2026' table.

    Args:
        html: Full HTML document string.

    Returns:
        List of dictionaries mapping each expected column header to its raw cell text.

    Raises:
        TableNotFoundError: If the target table cannot be found.
        SchemaMismatchError: If the table headers do not match EXPECTED_HEADERS.
    """
    if not html or not html.strip():
        raise TableNotFoundError("Cannot parse empty HTML content.")

    soup = BeautifulSoup(html, "html.parser")
    table = _find_target_table(soup)
    headers = _extract_headers(table)

    tbody = table.find("tbody")
    if tbody is None:
        raise TableNotFoundError("Target table is missing a <tbody> element.")

    raw_rows: List[Dict[str, str]] = []
    for row_index, tr in enumerate(tbody.find_all("tr"), start=1):
        cells = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
        if not cells:
            logger.debug("Skipping empty row %d in target table", row_index)
            continue

        if len(cells) != len(headers):
            logger.warning(
                "Row %d has %d cells, expected %d; marking incomplete",
                row_index,
                len(cells),
                len(headers),
            )
            # Pad or truncate while preserving alignment so validator can reject cleanly.
            padded = cells + [""] * max(0, len(headers) - len(cells))
            raw_rows.append(dict(zip(headers, padded[: len(headers)])))
            continue

        raw_rows.append(dict(zip(headers, cells)))

    logger.info("Extracted %d raw rows from '%s'", len(raw_rows), TARGET_SECTION_TITLE)
    return raw_rows
