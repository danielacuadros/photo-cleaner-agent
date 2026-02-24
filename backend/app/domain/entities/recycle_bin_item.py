"""Domain entity for recycle bin index records."""

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class RecycleBinItem:
    """A tracked item moved into the internal recycle bin."""

    item_id: str
    run_id: str
    original_path: str
    bin_path: str
    deleted_at: str
    status: str = "active"
    restored_at: str | None = None
    deleted_permanently_at: str | None = None

    @classmethod
    def create(cls, item_id: str, run_id: str, original_path: Path, bin_path: Path) -> "RecycleBinItem":
        """Build a new active recycle-bin item."""
        return cls(
            item_id=item_id,
            run_id=run_id,
            original_path=str(original_path),
            bin_path=str(bin_path),
            deleted_at=datetime.now(timezone.utc).isoformat(),
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a dictionary."""
        return asdict(self)

