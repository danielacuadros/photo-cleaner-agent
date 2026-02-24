"""Main API v1 router."""

from fastapi import APIRouter

from app.api.v1.routers.health import router as health_router
from app.api.v1.routers.recycle_bin import router as recycle_bin_router
from app.api.v1.routers.scan import router as scan_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(scan_router)
api_router.include_router(recycle_bin_router)

