"""Recycle bin endpoints."""

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_recycle_bin_service
from app.schemas.recycle_bin import (
    EmptyRecycleBinRequest,
    EmptyRecycleBinResponse,
    RecycleBinItemResponse,
    RecycleBinListResponse,
    RestoreItemRequest,
)
from app.services.recycle_bin_service import RecycleBinService

router = APIRouter(prefix="/recycle-bin", tags=["recycle-bin"])


@router.get("", response_model=RecycleBinListResponse)
def list_recycle_bin(
    base_dir: str = Query(..., min_length=1),
    recycle_bin_service: RecycleBinService = Depends(get_recycle_bin_service),
) -> RecycleBinListResponse:
    """List active recycle bin items."""
    try:
        items = recycle_bin_service.list_items(base_dir=Path(base_dir).expanduser().resolve())
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return RecycleBinListResponse(
        base_dir=base_dir,
        items=[RecycleBinItemResponse(**item.to_dict()) for item in items],
    )


@router.post("/restore", response_model=RecycleBinItemResponse)
def restore_recycle_bin_item(
    request: RestoreItemRequest,
    recycle_bin_service: RecycleBinService = Depends(get_recycle_bin_service),
) -> RecycleBinItemResponse:
    """Restore one recycle bin item."""
    try:
        restored_item = recycle_bin_service.restore_item(
            base_dir=Path(request.base_dir).expanduser().resolve(),
            item_id=request.item_id,
            restore_to=Path(request.restore_to).expanduser().resolve() if request.restore_to else None,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return RecycleBinItemResponse(**restored_item.to_dict())


@router.post("/empty", response_model=EmptyRecycleBinResponse)
def empty_recycle_bin(
    request: EmptyRecycleBinRequest,
    recycle_bin_service: RecycleBinService = Depends(get_recycle_bin_service),
) -> EmptyRecycleBinResponse:
    """Permanently remove all active recycle bin files."""
    try:
        deleted_count = recycle_bin_service.empty_bin(
            base_dir=Path(request.base_dir).expanduser().resolve(),
            confirm=request.confirm,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return EmptyRecycleBinResponse(base_dir=request.base_dir, deleted_count=deleted_count)

