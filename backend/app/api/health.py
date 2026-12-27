"""Health check endpoint."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["health"])


class HealthData(BaseModel):
    status: Literal["ok"]


class HealthResponse(BaseModel):
    data: HealthData
    meta: dict[str, str]


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Report that the API process is responding."""
    return HealthResponse(data=HealthData(status="ok"), meta={})
