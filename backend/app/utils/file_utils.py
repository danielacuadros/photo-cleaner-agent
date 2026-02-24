"""Filesystem helper functions."""

from pathlib import Path


def ensure_unique_path(target_path: Path) -> Path:
    """Return a collision-safe path by appending an incrementing suffix."""
    if not target_path.exists():
        return target_path

    stem = target_path.stem
    suffix = target_path.suffix
    parent = target_path.parent
    counter = 1

    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def is_subpath(candidate: Path, parent: Path) -> bool:
    """Return whether candidate path is inside parent path."""
    try:
        candidate.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False

