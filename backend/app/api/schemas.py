from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# --- Auth ---

class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --- Cars ---

class CarFilter(BaseModel):
    """Параметры фильтрации — используется и API, и ботом."""
    brand: str | None = None
    model: str | None = None
    color: str | None = None
    year_from: int | None = None
    year_to: int | None = None
    price_from: int | None = None
    price_to: int | None = None


class CarSort(BaseModel):
    sort_by: Literal["price", "year", "brand", "model", "created_at"] = "created_at"
    sort_order: Literal["asc", "desc"] = "desc"


class Pagination(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class CarResponse(BaseModel):
    id: int
    brand: str
    model: str
    year: int
    price: int
    color: str
    brand_en: str | None
    model_en: str | None
    color_en: str | None
    url: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PaginatedCarsResponse(BaseModel):
    items: list[CarResponse]
    total: int
    page: int
    page_size: int
    pages: int


# --- Filter Options ---

class FilterOption(BaseModel):
    value: str
    label: str


class ModelFilterOption(BaseModel):
    value: str
    label: str
    brand: str


class FilterOptionsResponse(BaseModel):
    brands: list[FilterOption]
    models: list[ModelFilterOption]
    colors: list[FilterOption]
    year_min: int
    year_max: int
