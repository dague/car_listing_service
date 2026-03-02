import asyncio
import json
import logging
from datetime import datetime, UTC
from pathlib import Path

import bcrypt
from sqlalchemy import select, func, insert
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import async_session
from app.models.car import Car
from app.models.user import User

logger = logging.getLogger(__name__)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


async def seed_admin(session: AsyncSession | None = None) -> None:
    """Создать дефолтного админа, если не существует.

    Использует INSERT ON CONFLICT DO NOTHING — безопасно при параллельном запуске
    нескольких инстансов (нет гонки между SELECT и INSERT).

    Args:
        session: Async-сессия БД. Если None — создаёт свою через async_session().
                 Параметр нужен для тестов (передаём тестовую сессию).
    """
    settings = get_settings()

    async def _do_seed(s: AsyncSession) -> None:
        stmt = pg_insert(User).values(
            username=settings.admin_username,
            password_hash=hash_password(settings.admin_password),
        ).on_conflict_do_nothing(index_elements=["username"])

        result = await s.execute(stmt)
        await s.commit()

        if result.rowcount > 0:
            logger.info("Created admin user '%s'", settings.admin_username)
        else:
            logger.debug("Admin user '%s' already exists, skipping seed", settings.admin_username)

    if session is not None:
        await _do_seed(session)
    else:
        async with async_session() as s:
            await _do_seed(s)


SEED_FILE = Path(__file__).resolve().parent.parent / "seed" / "cars.json"


async def seed_cars() -> None:
    """Заполнить таблицу cars из фикстуры, если она пуста."""
    if not SEED_FILE.exists():
        logger.debug("Seed file not found: %s", SEED_FILE)
        return

    async with async_session() as session:
        count = (await session.execute(
            select(func.count(Car.id))
        )).scalar_one()

        if count > 0:
            logger.debug("Cars table has %d records, skipping seed", count)
            return

        records = json.loads(SEED_FILE.read_text(encoding="utf-8"))
        now = datetime.now(UTC).replace(tzinfo=None)

        for rec in records:
            rec["is_active"] = True
            rec["last_seen_at"] = now

        await session.execute(insert(Car), records)
        await session.commit()

        logger.info("Seeded %d cars from fixture", len(records))


if __name__ == "__main__":
    asyncio.run(seed_admin())
