"""FastAPI route definitions for car prices, brands, and health."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from pymongo.database import Database

from backend.dependencies import get_database
from backend.schemas import (
    BrandListResponse,
    CarDetailResponse,
    CarListResponse,
    HealthResponse,
)
from backend.service import (
    SortOption,
    check_database_health,
    get_car_by_id,
    list_brands,
    list_cars,
)
from db.exceptions import DatabaseConnectionError

router = APIRouter(prefix="/api", tags=["cars"])


@router.get("/cars", response_model=CarListResponse)
def get_cars(
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
    limit: int = Query(default=10, ge=1, le=100, description="Items per page (1-100)"),
    brand: Optional[str] = Query(default=None, max_length=60, description="Filter by brand"),
    search: Optional[str] = Query(default=None, max_length=80, description="Search by model"),
    sort: SortOption = Query(default="brand_asc", description="Sort order"),
    db: Database = Depends(get_database),
) -> CarListResponse:
    """Return paginated, filtered, and sorted new car prices."""
    cars, pagination = list_cars(
        db=db,
        page=page,
        limit=limit,
        brand=brand,
        search=search,
        sort=sort,
    )
    return CarListResponse(success=True, data=cars, pagination=pagination)


@router.get("/cars/{car_id}", response_model=CarDetailResponse)
def get_car_detail(
    car_id: str,
    db: Database = Depends(get_database),
) -> CarDetailResponse:
    """Return details for a single car by car_id."""
    car = get_car_by_id(db=db, car_id=car_id)
    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Car '{car_id}' not found.",
        )
    return CarDetailResponse(success=True, data=car)


@router.get("/brands", response_model=BrandListResponse)
def get_brands(db: Database = Depends(get_database)) -> BrandListResponse:
    """Return sorted unique car brands available in the database."""
    brands = list_brands(db=db)
    return BrandListResponse(success=True, data=brands)


@router.get("/health", response_model=HealthResponse)
def get_health(db: Database = Depends(get_database)) -> JSONResponse:
    """Check API and MongoDB Atlas connectivity without exposing internals."""
    try:
        check_database_health(db)
        payload = HealthResponse(success=True, status="ok", database="connected")
        return JSONResponse(status_code=status.HTTP_200_OK, content=payload.model_dump())
    except DatabaseConnectionError:
        payload = HealthResponse(
            success=False, status="degraded", database="disconnected"
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=payload.model_dump(),
        )
