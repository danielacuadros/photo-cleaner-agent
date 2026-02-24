"""Service handling safe filesystem operations."""

import shutil
from pathlib import Path

from app.utils.file_utils import ensure_unique_path


class FileOperationService:
    """Safe copy and move file operations with collision handling."""

    def copy_to_directory(self, source_path: Path, target_dir: Path) -> Path:
        """Copy file to target directory and return final destination path."""
        target_dir.mkdir(parents=True, exist_ok=True)
        destination = ensure_unique_path(target_dir / source_path.name)
        shutil.copy2(source_path, destination)
        return destination

    def move_to_directory(self, source_path: Path, target_dir: Path) -> Path:
        """Move file to target directory and return final destination path."""
        target_dir.mkdir(parents=True, exist_ok=True)
        destination = ensure_unique_path(target_dir / source_path.name)
        shutil.move(str(source_path), str(destination))
        return destination

