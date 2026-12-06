"""Validation and deduplication for normalized car price records."""

import logging
from typing import Dict, List, Tuple

from scraper.exceptions import ValidationError
from scraper.normalizer import NormalizedCarRecord, normalize_row

logger = logging.getLogger(__name__)


def validate_and_deduplicate(
    raw_rows: List[Dict[str, str]],
) -> Tuple[List[NormalizedCarRecord], Dict[str, int]]:
    """Normalize, validate, and deduplicate extracted car rows.

    Args:
        raw_rows: Raw row dictionaries from the HTML parser.

    Returns:
        Tuple of (valid_records, stats_dict) where stats_dict tracks
        raw_count, valid_count, skipped_invalid, and duplicates_removed.

    Raises:
        ValidationError: If no valid records remain after validation.
    """
    if not raw_rows:
        raise ValidationError("No rows were extracted from the target table.")

    records: List[NormalizedCarRecord] = []
    seen_ids: set[str] = set()
    skipped_invalid = 0
    duplicates_removed = 0

    for index, raw_row in enumerate(raw_rows, start=1):
        normalized = normalize_row(raw_row)
        if normalized is None:
            skipped_invalid += 1
            logger.warning("Skipping invalid or incomplete row %d: %s", index, raw_row)
            continue

        car_id = normalized["car_id"]
        if not car_id:
            skipped_invalid += 1
            logger.warning("Skipping row %d with empty car_id: %s", index, raw_row)
            continue

        if car_id in seen_ids:
            duplicates_removed += 1
            logger.warning("Duplicate car_id '%s' detected at row %d; skipping", car_id, index)
            continue

        seen_ids.add(car_id)
        records.append(normalized)

    if not records:
        raise ValidationError(
            f"All {len(raw_rows)} extracted rows failed validation."
        )

    stats = {
        "raw_count": len(raw_rows),
        "valid_count": len(records),
        "skipped_invalid": skipped_invalid,
        "duplicates_removed": duplicates_removed,
    }
    logger.info("Validation summary: %s", stats)
    return records, stats
