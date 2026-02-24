"""Database placeholder module for future integration."""

from dataclasses import dataclass


@dataclass(slots=True)
class DatabaseConfig:
    """Minimal placeholder for future database configuration."""

    url: str = ""
    echo: bool = False

