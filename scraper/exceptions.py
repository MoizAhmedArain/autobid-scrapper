"""Domain exceptions for the New Car Prices scraper."""


class ScraperError(Exception):
    """Base exception for all scraper failures."""


class FetchError(ScraperError):
    """Raised when fetching the source webpage fails."""


class TableNotFoundError(ScraperError):
    """Raised when the target New Car Prices table cannot be located."""


class SchemaMismatchError(ScraperError):
    """Raised when the target table headers do not match expected columns."""


class ValidationError(ScraperError):
    """Raised when extracted data fails validation or is empty."""
