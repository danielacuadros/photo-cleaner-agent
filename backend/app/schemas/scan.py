"""Schemas related to scan execution and responses."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.domain.enums.scan_mode import ScanMode


class ScanRunRequest(BaseModel):
    """Request body for a scan run."""

    base_dir: str = Field(..., min_length=1)
    source_dirs: list[str] = Field(..., min_length=1)
    mode: ScanMode = ScanMode.COPY
    phash_threshold: int | None = Field(default=None, ge=0, le=64)


class ProcessedFileResponse(BaseModel):
    """A file processed during scan execution."""

    source_path: str
    category: Literal["LIMPIAS", "DUPLICADOS", "SCREENSHOTS"]
    media_type: Literal["image", "video"]
    action: Literal["copied", "moved", "recycled", "skipped", "error"]
    output_path: str | None = None
    recycle_bin_item_id: str | None = None
    recycle_bin_path: str | None = None
    duplicate_of: str | None = None
    reason: str | None = None
    error: str | None = None


class ScanRunResponse(BaseModel):
    """Scan run details."""

    run_id: str
    base_dir: str
    mode: ScanMode
    source_dirs: list[str]
    phash_threshold: int
    started_at: datetime
    finished_at: datetime
    totals: dict[str, int]
    reports: dict[str, str]
    items: list[ProcessedFileResponse]


class ScanRunAcceptedResponse(BaseModel):
    """Response returned when a scan starts and finishes."""

    run_id: str
    started_at: datetime
    finished_at: datetime
    totals: dict[str, int]

