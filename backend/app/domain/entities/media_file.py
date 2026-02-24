"""Domain entity for discovered media files."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal


@dataclass(slots=True)
class MediaFile:
    """Represents a media file discovered during scanning."""

    path: Path
    media_type: Literal["image", "video"]
    size_bytes: int
    name: str
    extension: str
    width: int | None = None
    height: int | None = None
    image_hash: str | None = None

