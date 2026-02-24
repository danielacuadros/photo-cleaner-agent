"""Schemas for health endpoints."""

from datetime import datetime

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Service health payload."""

    status: str
    timestamp: datetime

