"""Экспорт активных объявлений из БД в seed/cars.json.

Запуск: docker compose exec backend python -m app.scripts.export_seed
"""
import asyncio
import json
import logging
from pathlib import Path

from sqlalchemy import select

from app.database import async_session
from app.models.car import Car

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SEED_FILE = Path(__file__).resolve().parent.parent.parent / "seed" / "cars.json"

EXPORT_FIELDS = [
    "source", "source_id", "brand", "model", "year", "price", "color",
    "brand_en", "model_en", "color_en", "url",
]


async def export() -> None:
    async with async_session() as session:
        result = await session.execute(
            select(Car).where(Car.is_active.is_(True)).order_by(Car.id)
        )
        cars = result.scalars().all()

    records = [
        {field: getattr(car, field) for field in EXPORT_FIELDS}
        for car in cars
    ]

    SEED_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(SEED_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False)

    logger.info("Exported %d cars to %s", len(records), SEED_FILE)


if __name__ == "__main__":
    asyncio.run(export())
