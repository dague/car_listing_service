import math

from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import (
    CarFilter, CarSort, Pagination,
    PaginatedCarsResponse, CarResponse, FilterOptionsResponse,
)
from app.repositories.car_repository import CarRepository


class CarService:
    def __init__(self, session: AsyncSession) -> None:
        self._repo = CarRepository(session)

    async def search_cars(
        self,
        filters: CarFilter,
        sorting: CarSort,
        pagination: Pagination,
    ) -> PaginatedCarsResponse:
        """Поиск автомобилей. Используется и API, и Telegram-ботом."""
        cars, total = await self._repo.get_cars(filters, sorting, pagination)
        pages: int = math.ceil(total / pagination.page_size) if total > 0 else 0

        return PaginatedCarsResponse(
            items=[CarResponse.model_validate(car) for car in cars],
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            pages=pages,
        )

    async def get_filter_options(self) -> FilterOptionsResponse:
        return await self._repo.get_filter_options()
