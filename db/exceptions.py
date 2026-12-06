"""Database-specific exceptions."""


class DatabaseError(Exception):
    """Base exception for database operations."""


class DatabaseConfigError(DatabaseError):
    """Raised when required MongoDB configuration is missing or invalid."""


class DatabaseConnectionError(DatabaseError):
    """Raised when connecting to or pinging MongoDB fails."""


class DatabaseWriteError(DatabaseError):
    """Raised when a MongoDB write or index operation fails."""
