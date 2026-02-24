"""Hash-related helper functions."""

from pathlib import Path

import imagehash
from PIL import Image, UnidentifiedImageError


def compute_phash(image_path: Path) -> str | None:
    """Return perceptual hash in hexadecimal format for an image file."""
    try:
        with Image.open(image_path) as image:
            return str(imagehash.phash(image))
    except (FileNotFoundError, PermissionError, OSError, UnidentifiedImageError):
        return None


def hamming_distance(hash_a: str, hash_b: str) -> int:
    """Compute Hamming distance between two perceptual hashes."""
    return int(imagehash.hex_to_hash(hash_a) - imagehash.hex_to_hash(hash_b))

