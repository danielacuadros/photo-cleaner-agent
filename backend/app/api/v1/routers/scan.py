"""Scan endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_scan_service
from app.schemas.scan import (
    ProcessedFileResponse,
    ScanRunAcceptedResponse,
    ScanRunRequest,
    ScanRunResponse,
)
from app.services.scan_service import ScanService

router = APIRouter(prefix="/scan", tags=["scan"])


@router.post("/run", response_model=ScanRunAcceptedResponse, status_code=status.HTTP_200_OK)
def run_scan(request: ScanRunRequest, scan_service: ScanService = Depends(get_scan_service)) -> ScanRunAcceptedResponse:
    """Run a scan and return aggregate summary."""
    try:
        payload = scan_service.run_scan(request)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return ScanRunAcceptedResponse(
        run_id=payload["run_id"],
        started_at=payload["started_at"],
        finished_at=payload["finished_at"],
        totals=payload["totals"],
    )


@router.get("/{run_id}", response_model=ScanRunResponse)
def get_run(run_id: str, scan_service: ScanService = Depends(get_scan_service)) -> ScanRunResponse:
    """Get full scan run payload by run id."""
    payload = scan_service.get_run(run_id)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found.")
    return ScanRunResponse(**payload)


@router.get("/{run_id}/duplicates", response_model=list[ProcessedFileResponse])
def get_duplicates(run_id: str, scan_service: ScanService = Depends(get_scan_service)) -> list[ProcessedFileResponse]:
    """Get duplicate files for a run."""
    payload = scan_service.get_run(run_id)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found.")
    return [ProcessedFileResponse(**item) for item in scan_service.get_duplicates(run_id)]


@router.get("/{run_id}/screenshots", response_model=list[ProcessedFileResponse])
def get_screenshots(
    run_id: str,
    scan_service: ScanService = Depends(get_scan_service),
) -> list[ProcessedFileResponse]:
    """Get screenshot files for a run."""
    payload = scan_service.get_run(run_id)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found.")
    return [ProcessedFileResponse(**item) for item in scan_service.get_screenshots(run_id)]

