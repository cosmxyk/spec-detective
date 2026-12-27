"""Environment-backed application settings."""

import os


def get_cors_origins() -> list[str]:
    """Return configured CORS origins from a comma-separated environment value."""
    value = os.getenv("CORS_ORIGINS", "http://localhost:3001")
    return [origin.strip() for origin in value.split(",") if origin.strip()]
