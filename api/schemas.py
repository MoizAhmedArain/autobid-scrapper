"""Pydantic request and response schemas for the FastAPI backend."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class CarOut(BaseModel):
    """Serialized representation of a single new car record."""

    model_config = ConfigDict(from_attributes=True)

    car_id: str
    brand: str
    model: str
    engine: str
    transmission: str
    price_pkr: int = Field(..., gt=0)
    price_display: str
    segment: str
    source_url: Optional[str] = None
    first_seen_at: Optional[datetime] = None
    last_seen_at: Optional[datetime] = None
    last_updated_at: Optional[datetime] = None


class PaginationMeta(BaseModel):
    """Pagination metadata for list responses."""

    page: int = Field(..., ge=1)
    limit: int = Field(..., ge=1)
    total: int = Field(..., ge=0)
    total_pages: int = Field(..., ge=0)
    has_next: bool
    has_prev: bool


class CarListResponse(BaseModel):
    """Response envelope for GET /api/cars."""

    success: bool = True
    data: List[CarOut]
    pagination: PaginationMeta


class CarDetailResponse(BaseModel):
    """Response envelope for GET /api/cars/{car_id}."""

    success: bool = True
    data: CarOut


class BrandListResponse(BaseModel):
    """Response envelope for GET /api/brands."""

    success: bool = True
    data: List[str]


class HealthResponse(BaseModel):
    """Response envelope for GET /api/health."""

    success: bool
    status: str
    database: str


class ErrorResponse(BaseModel):
    """Consistent error response envelope."""

    success: bool = False
    error: str
    detail: str
