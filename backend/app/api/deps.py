"""Dependency providers for API routes."""

from fastapi import Depends, Request

from app.core.container import AppContainer
from app.services.recycle_bin_service import RecycleBinService
from app.services.scan_service import ScanService


def get_container(request: Request) -> AppContainer:
    """Return app container from application state."""
    return request.app.state.container


def get_scan_service(container: AppContainer = Depends(get_container)) -> ScanService:
    """Return scan service instance."""
    return container.scan_service


def get_recycle_bin_service(
    container: AppContainer = Depends(get_container),
) -> RecycleBinService:
    """Return recycle bin service instance."""
    return container.recycle_bin_service

