import logging
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.api.schemas import (
    LoginRequest,
    TokenResponse,
    CarFilter,
    CarSort,
    Pagination,
    PaginatedCarsResponse,
    FilterOptionsResponse,
)
from app.database import get_session
from app.services.auth_service import AuthService
from app.services.car_service import CarService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    session: AsyncSession = Depends(get_session),
) -> TokenResponse:
    auth_service = AuthService(session)
    token: str | None = await auth_service.authenticate(body.username, body.password)

    if token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    return TokenResponse(access_token=token)


@router.get("/cars/filter-options", response_model=FilterOptionsResponse)
async def get_filter_options(
    _username: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> FilterOptionsResponse:
    car_service = CarService(session)
    return await car_service.get_filter_options()


@router.get("/cars", response_model=PaginatedCarsResponse)
async def get_cars(
    brand: str | None = Query(None),
    model: str | None = Query(None),
    color: str | None = Query(None),
    year_from: int | None = Query(None),
    year_to: int | None = Query(None),
    price_from: int | None = Query(None),
    price_to: int | None = Query(None),
    sort_by: Literal["price", "year", "brand", "model", "created_at"] = Query("created_at"),
    sort_order: Literal["asc", "desc"] = Query("desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _username: str = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> PaginatedCarsResponse:
    car_service = CarService(session)

    return await car_service.search_cars(
        filters=CarFilter(
            brand=brand, model=model, color=color,
            year_from=year_from, year_to=year_to,
            price_from=price_from, price_to=price_to,
        ),
        sorting=CarSort(sort_by=sort_by, sort_order=sort_order),
        pagination=Pagination(page=page, page_size=page_size),
    )
