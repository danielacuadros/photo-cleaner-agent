"""Domain entity for scan run metadata."""

from dataclasses import dataclass, field


@dataclass(slots=True)
class ScanRun:
    """Stores core metadata for a scan execution."""

    run_id: str
    base_dir: str
    mode: str
    started_at: str
    finished_at: str
    totals: dict[str, int] = field(default_factory=dict)

