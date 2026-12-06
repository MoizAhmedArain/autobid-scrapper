"""HTTP client for fetching the source HTML page with controlled retries."""

import logging
import time
from typing import Optional

import requests

from scraper.config import (
    DEFAULT_TIMEOUT_SECONDS,
    MAX_RETRIES,
    RETRY_BACKOFF_SECONDS,
    SOURCE_URL,
    USER_AGENT,
)
from scraper.exceptions import FetchError

logger = logging.getLogger(__name__)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def fetch_html(
    url: str = SOURCE_URL,
    timeout: int = DEFAULT_TIMEOUT_SECONDS,
    max_retries: int = MAX_RETRIES,
    backoff_seconds: float = RETRY_BACKOFF_SECONDS,
    session: Optional[requests.Session] = None,
) -> str:
    """Fetch HTML content from the target URL with timeout and retry handling.

    Args:
        url: Target webpage URL.
        timeout: Request timeout in seconds.
        max_retries: Maximum number of attempts before failing.
        backoff_seconds: Base delay between retry attempts.
        session: Optional requests.Session for connection reuse or testing.

    Returns:
        Decoded HTML response body as a non-empty string.

    Raises:
        FetchError: If all attempts fail or the response body is empty.
    """
    if max_retries < 1:
        raise ValueError("max_retries must be at least 1")

    client = session or requests.Session()
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }

    last_error: Optional[Exception] = None

    for attempt in range(1, max_retries + 1):
        try:
            logger.info("Fetching %s (attempt %d/%d)", url, attempt, max_retries)
            response = client.get(url, headers=headers, timeout=timeout)

            if response.status_code in RETRYABLE_STATUS_CODES:
                raise FetchError(
                    f"Retryable HTTP status {response.status_code} from {url}"
                )

            response.raise_for_status()

            html = response.text
            if not html or not html.strip():
                raise FetchError(f"Empty HTML response received from {url}")

            return html

        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            # Non-retryable 4xx errors fail immediately.
            raise FetchError(f"HTTP error {status} fetching {url}: {exc}") from exc

        except (requests.RequestException, FetchError) as exc:
            last_error = exc
            logger.warning(
                "Attempt %d/%d failed for %s: %s", attempt, max_retries, url, exc
            )
            if attempt < max_retries and backoff_seconds > 0:
                time.sleep(backoff_seconds * attempt)

    raise FetchError(
        f"Failed to fetch {url} after {max_retries} attempts: {last_error}"
    ) from last_error
