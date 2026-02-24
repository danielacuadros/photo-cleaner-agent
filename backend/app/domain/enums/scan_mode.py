"""Scan operation mode definitions."""

from enum import Enum


class ScanMode(str, Enum):
    """How files should be handled after classification."""

    COPY = "copy"
    MOVE = "move"
    DELETE = "delete"

