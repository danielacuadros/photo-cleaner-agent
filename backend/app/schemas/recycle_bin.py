"""Schemas for recycle bin endpoints."""

from pydantic import BaseModel, Field


class RecycleBinItemResponse(BaseModel):
    """Response model for recycle bin records."""

    item_id: str
    run_id: str
    original_path: str
    bin_path: str
    deleted_at: str
    status: str
    restored_at: str | None = None
    deleted_permanently_at: str | None = None


class RecycleBinListResponse(BaseModel):
    """List of recycle bin records."""

    base_dir: str
    items: list[RecycleBinItemResponse]


class RestoreItemRequest(BaseModel):
    """Restore a file from recycle bin."""

    base_dir: str = Field(..., min_length=1)
    item_id: str = Field(..., min_length=1)
    restore_to: str | None = None


class EmptyRecycleBinRequest(BaseModel):
    """Empty recycle bin request with explicit confirmation."""

    base_dir: str = Field(..., min_length=1)
    confirm: bool = False


class EmptyRecycleBinResponse(BaseModel):
    """Result of emptying recycle bin."""

    base_dir: str
    deleted_count: int

