import logging
from datetime import datetime, timedelta, UTC

from sqlalchemy import select, func, update, and_, or_
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas import (
    CarFilter, CarSort, Pagination,
    FilterOption, ModelFilterOption, FilterOptionsResponse,
)
from app.models.car import Car

logger = logging.getLogger(__name__)


class CarRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_cars(
        self,
        filters: CarFilter,
        sorting: CarSort,
        pagination: Pagination,
    ) -> tuple[list[Car], int]:
        """Получить список с фильтрацией, сортировкой, пагинацией. Возвращает (cars, total)."""
        query = select(Car).where(Car.is_active.is_(True))
        count_query = select(func.count(Car.id)).where(Car.is_active.is_(True))

        conditions: list = self._build_filter_conditions(filters)
        for condition in conditions:
            query = query.where(condition)
            count_query = count_query.where(condition)

        total = (await self._session.execute(count_query)).scalar_one()

        sort_column = self._get_sort_column(sorting.sort_by)
        if sorting.sort_order == "asc":
            query = query.order_by(sort_column.asc(), Car.id.asc())
        else:
            query = query.order_by(sort_column.desc(), Car.id.desc())

        offset = (pagination.page - 1) * pagination.page_size
        query = query.offset(offset).limit(pagination.page_size)

        result = await self._session.execute(query)
        cars = list(result.scalars().all())

        return cars, total

    async def upsert_car(self, car_data: dict) -> Car:
        """
        Создать или обновить объявление.

        Стратегия:
        1. Дедупликация по URL: если объявление с тем же URL, но другим source_id уже есть
           в БД (source_id изменился на площадке), обновляем source_id и поля.
        2. Основной путь: INSERT ... ON CONFLICT(source, source_id) DO UPDATE
        """
        now = datetime.now(UTC).replace(tzinfo=None)

        # Шаг 1: дедупликация — ищем запись с тем же URL, но другим source_id
        # Сценарий: площадка переопубликовала объявление с новым ID, URL остался прежним
        existing_by_url = await self._find_by_url_different_source_id(
            source=car_data["source"],
            url=car_data["url"],
            source_id=car_data["source_id"],
        )
        if existing_by_url is not None:
            # Обновляем source_id и поля существующей записи — избегаем дубля по URL
            existing_by_url.source_id = car_data["source_id"]
            existing_by_url.brand = car_data["brand"]
            existing_by_url.model = car_data["model"]
            existing_by_url.year = car_data["year"]
            existing_by_url.price = car_data["price"]
            existing_by_url.color = car_data["color"]
            existing_by_url.brand_en = car_data.get("brand_en")
            existing_by_url.model_en = car_data.get("model_en")
            existing_by_url.color_en = car_data.get("color_en")
            existing_by_url.url = car_data["url"]
            existing_by_url.is_active = True
            existing_by_url.last_seen_at = now
            existing_by_url.updated_at = now
            await self._session.commit()
            logger.info(
                "Updated source_id to %s via URL dedup",
                car_data["source_id"],
            )
            return existing_by_url

        # Шаг 2: основной upsert по (source, source_id)
        stmt = pg_insert(Car).values(
            **car_data,
            is_active=True,
            last_seen_at=now,
        )
        stmt = stmt.on_conflict_do_update(
            constraint="uq_source_source_id",
            set_={
                "brand": stmt.excluded.brand,
                "model": stmt.excluded.model,
                "year": stmt.excluded.year,
                "price": stmt.excluded.price,
                "color": stmt.excluded.color,
                "brand_en": stmt.excluded.brand_en,
                "model_en": stmt.excluded.model_en,
                "color_en": stmt.excluded.color_en,
                "url": stmt.excluded.url,
                "is_active": True,
                "last_seen_at": now,
                "updated_at": now,
            },
        ).returning(Car)

        result = await self._session.execute(stmt)
        car: Car = result.scalar_one()
        await self._session.commit()
        return car

    async def get_filter_options(self) -> FilterOptionsResponse:
        """Уникальные значения для Select-фильтров на фронтенде."""
        active = Car.is_active.is_(True)

        # Бренды
        rows = (await self._session.execute(
            select(Car.brand_en).distinct()
            .where(active, Car.brand_en.isnot(None))
            .order_by(Car.brand_en)
        )).scalars().all()
        brands = [FilterOption(value=v, label=v) for v in rows]

        # Модели (с привязкой к бренду для каскада)
        rows = (await self._session.execute(
            select(Car.model_en, Car.brand_en).distinct()
            .where(active, Car.model_en.isnot(None), Car.brand_en.isnot(None))
            .order_by(Car.model_en)
        )).all()
        models = [ModelFilterOption(value=m, label=m, brand=b) for m, b in rows]

        # Цвета (17 базовых)
        rows = (await self._session.execute(
            select(Car.color_en).distinct()
            .where(active, Car.color_en.isnot(None))
            .order_by(Car.color_en)
        )).scalars().all()
        colors = [FilterOption(value=v, label=v) for v in rows]

        # Диапазон годов
        row = (await self._session.execute(
            select(func.min(Car.year), func.max(Car.year)).where(active)
        )).one()

        return FilterOptionsResponse(
            brands=brands,
            models=models,
            colors=colors,
            year_min=row[0],
            year_max=row[1],
        )

    async def deactivate_stale(self, threshold_hours: int) -> int:
        """Пометить is_active=False записи, не встречавшиеся дольше threshold_hours."""
        cutoff = datetime.now(UTC).replace(tzinfo=None) - timedelta(hours=threshold_hours)
        result = await self._session.execute(
            update(Car)
            .values(is_active=False)
            .where(and_(Car.is_active.is_(True), Car.last_seen_at < cutoff))
            .returning(Car.id)
        )
        deactivated = len(result.all())
        await self._session.commit()

        if deactivated > 0:
            logger.info(
                "Deactivated %d stale listings (threshold=%dh)",
                deactivated,
                threshold_hours,
            )

        return deactivated

    async def _find_by_url_different_source_id(
        self, source: str, url: str, source_id: str
    ) -> Car | None:
        """
        Найти запись с тем же URL, но другим source_id.
        Сценарий: площадка переопубликовала объявление с новым ID, URL остался.
        Без этой проверки возникнет дубль (старая запись + новая с другим source_id).
        """
        # url не уникален в схеме — может быть несколько записей, берём последнюю
        result = await self._session.execute(
            select(Car)
            .where(
                and_(
                    Car.source == source,
                    Car.url == url,
                    Car.source_id != source_id,
                )
            )
            .order_by(Car.id.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    @staticmethod
    def _escape_like(value: str) -> str:
        """Экранировать спецсимволы LIKE/ILIKE (%, _)."""
        return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

    def _build_filter_conditions(self, filters: CarFilter) -> list:
        conditions: list = []

        if filters.brand:
            escaped = self._escape_like(filters.brand)
            conditions.append(or_(
                Car.brand.ilike(f"%{escaped}%"),
                Car.brand_en.ilike(f"%{escaped}%"),
            ))
        if filters.model:
            escaped = self._escape_like(filters.model)
            conditions.append(or_(
                Car.model.ilike(f"%{escaped}%"),
                Car.model_en.ilike(f"%{escaped}%"),
            ))
        if filters.color:
            escaped = self._escape_like(filters.color)
            conditions.append(or_(
                Car.color.ilike(f"%{escaped}%"),
                Car.color_en.ilike(f"%{escaped}%"),
            ))
        if filters.year_from is not None:
            conditions.append(Car.year >= filters.year_from)
        if filters.year_to is not None:
            conditions.append(Car.year <= filters.year_to)
        if filters.price_from is not None:
            conditions.append(Car.price >= filters.price_from)
        if filters.price_to is not None:
            conditions.append(Car.price <= filters.price_to)

        return conditions

    @staticmethod
    def _get_sort_column(sort_by: str):
        """Маппинг имени поля в колонку SQLAlchemy. Валидация — на уровне Pydantic (Literal)."""
        columns = {
            "price": Car.price,
            "year": Car.year,
            "brand": Car.brand,
            "model": Car.model,
            "created_at": Car.created_at,
        }
        return columns[sort_by]
