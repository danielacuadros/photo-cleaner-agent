"""Placeholder interfaces for future async/background tasks."""

from dataclasses import dataclass


@dataclass(slots=True)
class BackgroundTaskConfig:
    """Configuration placeholder for future task queue integration."""

    enabled: bool = False
    provider: str = "none"

