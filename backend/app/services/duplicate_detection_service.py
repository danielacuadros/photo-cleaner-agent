"""Service to identify duplicate media files."""

from pathlib import Path

from app.domain.entities.media_file import MediaFile
from app.utils.hash_utils import compute_phash, hamming_distance


class DuplicateDetectionService:
    """Detect duplicates for images and videos using independent strategies."""

    def __init__(self) -> None:
        self._seen_image_hashes: list[tuple[str, Path]] = []
        self._seen_video_fingerprints: dict[tuple[int, str], Path] = {}

    def detect(
        self, media_file: MediaFile, phash_threshold: int
    ) -> tuple[bool, str | None, str | None, str | None]:
        """Return duplicate status and metadata.

        Returns tuple:
        - is_duplicate
        - duplicate_of_path
        - reason
        - image_hash
        """
        if media_file.media_type == "image":
            return self._detect_image_duplicate(media_file, phash_threshold)
        return self._detect_video_duplicate(media_file)

    def _detect_image_duplicate(
        self, media_file: MediaFile, phash_threshold: int
    ) -> tuple[bool, str | None, str | None, str | None]:
        image_hash = compute_phash(media_file.path)
        if image_hash is None:
            return False, None, "phash_unavailable", None

        for existing_hash, existing_path in self._seen_image_hashes:
            distance = hamming_distance(image_hash, existing_hash)
            if distance <= phash_threshold:
                return True, str(existing_path), f"phash_distance={distance}", image_hash

        self._seen_image_hashes.append((image_hash, media_file.path))
        return False, None, None, image_hash

    def _detect_video_duplicate(
        self, media_file: MediaFile
    ) -> tuple[bool, str | None, str | None, str | None]:
        fingerprint = (media_file.size_bytes, media_file.name.lower())
        existing_path = self._seen_video_fingerprints.get(fingerprint)
        if existing_path is not None:
            return True, str(existing_path), "video_fingerprint=size+filename", None

        self._seen_video_fingerprints[fingerprint] = media_file.path
        return False, None, None, None

