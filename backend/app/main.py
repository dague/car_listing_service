import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.router import router
from app.config import get_settings
from app.database import get_session
from app.logging_config import setup_logging
from app.scraper.worker import run_scraper_loop
from app.seed import seed_admin, seed_cars

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Настройка логирования, seed и запуск скрапера при старте приложения."""
    setup_logging()
    logger.info("Starting Car Listing Service")
    await seed_admin()
    await seed_cars()

    settings = get_settings()
    scraper_task: asyncio.Task | None = None

    # Запуск скрапера в фоне (отключается через SCRAPER_ENABLED=false для тестов)
    if settings.scraper_enabled:
        scraper_task = asyncio.create_task(run_scraper_loop())

    yield

    # Остановка скрапера при shutdown
    if scraper_task is not None:
        scraper_task.cancel()
        try:
            await scraper_task
        except asyncio.CancelledError:
            pass
    logger.info("Shutting down Car Listing Service")


app = FastAPI(title="Car Listing Service", lifespan=lifespan)

app.include_router(router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health(session: AsyncSession = Depends(get_session)) -> dict:
    """Проверка работоспособности приложения и подключения к БД. Без авторизации — используется Docker healthcheck."""
    await session.execute(text("SELECT 1"))
    return {"status": "ok", "db": "connected"}
