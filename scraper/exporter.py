"""JSON serialization and file output for validated car price data."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from scraper.config import SOURCE_URL, TARGET_SECTION_TITLE
from scraper.normalizer import NormalizedCarRecord


def build_payload(
    records: List[NormalizedCarRecord],
    stats: Dict[str, int],
    source_url: str = SOURCE_URL,
    section: str = TARGET_SECTION_TITLE,
    scraped_at: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Build the structured JSON payload with metadata and car records."""
    timestamp = (scraped_at or datetime.now(timezone.utc)).isoformat()
    return {
        "source_url": source_url,
        "section": section,
        "scraped_at": timestamp,
        "record_count": len(records),
        "stats": stats,
        "records": records,
    }


def save_json(payload: Dict[str, Any], output_path: Path) -> Path:
    """Write the payload dictionary to a UTF-8 formatted JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)
    return output_path
