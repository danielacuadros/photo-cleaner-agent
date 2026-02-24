"""Service for internal recycle bin management."""

import json
import shutil
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.domain.entities.recycle_bin_item import RecycleBinItem
from app.infrastructure.filesystem.path_manager import PathManager
from app.utils.file_utils import ensure_unique_path


class RecycleBinService:
    """Manage recycle bin entries and file lifecycle."""

    _lock = threading.Lock()

    def __init__(self, path_manager: PathManager) -> None:
        self._path_manager = path_manager

    def list_items(self, base_dir: Path, include_non_active: bool = False) -> list[RecycleBinItem]:
        """Return recycle bin items from index file."""
        paths = self._path_manager.prepare_base_structure(base_dir)
        entries = self._load_entries(paths.recycle_index_file)
        if include_non_active:
            return entries
        return [item for item in entries if item.status == "active"]

    def send_to_bin(self, source_path: Path, base_dir: Path, run_id: str) -> RecycleBinItem:
        """Move file to internal recycle bin and append index record."""
        paths = self._path_manager.prepare_base_structure(base_dir)

        unique_prefix = uuid.uuid4().hex
        raw_destination = paths.recycle_files_dir / f"{unique_prefix}_{source_path.name}"
        destination = ensure_unique_path(raw_destination)
        destination.parent.mkdir(parents=True, exist_ok=True)

        shutil.move(str(source_path), str(destination))

        item = RecycleBinItem.create(
            item_id=uuid.uuid4().hex,
            run_id=run_id,
            original_path=source_path,
            bin_path=destination,
        )
        self._append_entry(paths.recycle_index_file, item)
        return item

    def restore_item(self, base_dir: Path, item_id: str, restore_to: Path | None = None) -> RecycleBinItem:
        """Restore one active item by id."""
        paths = self._path_manager.prepare_base_structure(base_dir)

        with self._lock:
            entries = self._load_entries(paths.recycle_index_file)
            target = next((entry for entry in entries if entry.item_id == item_id), None)
            if target is None:
                raise ValueError(f"Recycle bin item not found: {item_id}")
            if target.status != "active":
                raise ValueError(f"Recycle bin item is not active: {item_id}")

            source_bin_path = Path(target.bin_path)
            if not source_bin_path.exists():
                raise FileNotFoundError(f"Recycle bin file not found: {source_bin_path}")

            destination = restore_to.resolve() if restore_to else Path(target.original_path).resolve()
            destination.parent.mkdir(parents=True, exist_ok=True)
            final_destination = ensure_unique_path(destination)

            shutil.move(str(source_bin_path), str(final_destination))

            target.status = "restored"
            target.restored_at = datetime.now(timezone.utc).isoformat()
            target.original_path = str(final_destination)

            self._write_entries(paths.recycle_index_file, entries)
            return target

    def empty_bin(self, base_dir: Path, confirm: bool) -> int:
        """Permanently delete all active files from recycle bin."""
        if not confirm:
            raise ValueError("Confirmation is required to empty recycle bin.")

        paths = self._path_manager.prepare_base_structure(base_dir)

        with self._lock:
            entries = self._load_entries(paths.recycle_index_file)
            deleted_count = 0
            now = datetime.now(timezone.utc).isoformat()

            for entry in entries:
                if entry.status != "active":
                    continue
                bin_path = Path(entry.bin_path)
                if bin_path.exists() and bin_path.is_file():
                    bin_path.unlink()
                    deleted_count += 1

                entry.status = "deleted"
                entry.deleted_permanently_at = now

            self._write_entries(paths.recycle_index_file, entries)
            return deleted_count

    def _append_entry(self, index_path: Path, item: RecycleBinItem) -> None:
        with self._lock:
            with index_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(item.to_dict(), ensure_ascii=False) + "\n")

    @staticmethod
    def _load_entries(index_path: Path) -> list[RecycleBinItem]:
        entries: list[RecycleBinItem] = []
        if not index_path.exists():
            return entries

        for raw_line in index_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line:
                continue
            payload = json.loads(line)
            entries.append(RecycleBinItem(**payload))

        return entries

    @staticmethod
    def _write_entries(index_path: Path, entries: list[RecycleBinItem]) -> None:
        with index_path.open("w", encoding="utf-8") as handle:
            for entry in entries:
                handle.write(json.dumps(entry.to_dict(), ensure_ascii=False) + "\n")
