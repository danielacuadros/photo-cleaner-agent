"""Service to discover media files from local folders."""

import logging
import os
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from app.domain.constants import IMAGE_EXTENSIONS, VIDEO_EXTENSIONS
from app.domain.entities.media_file import MediaFile


class MediaDiscoveryService:
    """Find images and videos recursively in source directories."""

    _skip_dir_names = {"SALIDAS", "PAPELERA", "REPORTES", "LOGS"}

    def discover(self, source_dirs: list[Path], logger: logging.Logger) -> list[MediaFile]:
        """Recursively discover media files from all source directories."""
        discovered: list[MediaFile] = []

        for source_dir in source_dirs:
            if not source_dir.exists() or not source_dir.is_dir():
                logger.warning("Skipping invalid source directory: %s", source_dir)
                continue

            for root, dirs, files in os.walk(source_dir, topdown=True):
                dirs[:] = [d for d in dirs if d.upper() not in self._skip_dir_names]

                for filename in files:
                    file_path = Path(root) / filename
                    extension = file_path.suffix.lower()

                    if extension in IMAGE_EXTENSIONS:
                        media_file = self._build_image_file(file_path)
                        if media_file:
                            discovered.append(media_file)
                    elif extension in VIDEO_EXTENSIONS:
                        media_file = self._build_video_file(file_path)
                        if media_file:
                            discovered.append(media_file)

        logger.info("Discovered %s media files", len(discovered))
        return discovered

    def _build_image_file(self, file_path: Path) -> MediaFile | None:
        """Build a media file entity for image files."""
        try:
            stat = file_path.stat()
            width, height = self._safe_get_image_dimensions(file_path)
            return MediaFile(
                path=file_path.resolve(),
                media_type="image",
                size_bytes=stat.st_size,
                name=file_path.name,
                extension=file_path.suffix.lower(),
                width=width,
                height=height,
            )
        except (FileNotFoundError, OSError, PermissionError):
            return None

    def _build_video_file(self, file_path: Path) -> MediaFile | None:
        """Build a media file entity for video files."""
        try:
            stat = file_path.stat()
            return MediaFile(
                path=file_path.resolve(),
                media_type="video",
                size_bytes=stat.st_size,
                name=file_path.name,
                extension=file_path.suffix.lower(),
            )
        except (FileNotFoundError, OSError, PermissionError):
            return None

    @staticmethod
    def _safe_get_image_dimensions(file_path: Path) -> tuple[int | None, int | None]:
        """Return image dimensions when possible."""
        try:
            with Image.open(file_path) as image:
                width, height = image.size
                return int(width), int(height)
        except (FileNotFoundError, PermissionError, OSError, UnidentifiedImageError):
            return None, None
