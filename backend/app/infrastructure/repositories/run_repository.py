"""Repository for persisted scan runs."""

import json
from pathlib import Path
from typing import Any


class FileRunRepository:
    """Store scan runs as JSON files on disk."""

    def __init__(self, storage_dir: Path) -> None:
        self._storage_dir = storage_dir
        self._storage_dir.mkdir(parents=True, exist_ok=True)

    def save(self, run_id: str, payload: dict[str, Any]) -> None:
        """Persist run payload for later retrieval."""
        run_file = self._storage_dir / f"{run_id}.json"
        run_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def get(self, run_id: str) -> dict[str, Any] | None:
        """Load persisted run payload by run id."""
        run_file = self._storage_dir / f"{run_id}.json"
        if not run_file.exists():
            return None
        return json.loads(run_file.read_text(encoding="utf-8"))

