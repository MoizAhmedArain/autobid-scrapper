"""Configuration constants for the New Car Prices scraper."""

SOURCE_URL = "https://www.pricedata.pk/automotive/car-prices-in-pakistan"
TARGET_SECTION_TITLE = "New Car Prices in Pakistan 2026"
TARGET_HEADING_ID = "new-cars"

EXPECTED_HEADERS = (
    "Brand",
    "Model",
    "Engine",
    "Transmission",
    "Price",
    "Segment",
)

DEFAULT_TIMEOUT_SECONDS = 20
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 1.0
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)
