import asyncio
import logging

from app.config import get_settings
from app.database import async_session
from app.repositories.car_repository import CarRepository
from app.scraper.http_client import fetch_page, create_http_client, REQUEST_DELAY_SECONDS
from app.scraper.parser import extract_detail_links, parse_detail_page, get_next_page_url, ParsedCar
from app.scraper.translations import translate_brand, translate_color, translate_model

logger = logging.getLogger(__name__)

CATALOG_START_URL: str = "https://www.carsensor.net/usedcar/index.html"


async def run_scraper_loop() -> None:
    """Основной цикл скрапера. Запускается при старте приложения, работает бесконечно."""
    settings = get_settings()
    interval = settings.scraper_interval_minutes * 60

    logger.info(
        "Scraper started: interval=%dm, inactive_threshold=%dh",
        settings.scraper_interval_minutes,
        settings.scraper_inactive_threshold_hours,
    )

    while True:
        try:
            await run_scrape_cycle()
        except Exception:
            logger.exception("Scrape cycle failed")

        logger.info("Next scrape cycle in %d minutes", settings.scraper_interval_minutes)
        await asyncio.sleep(interval)


async def run_scrape_cycle() -> None:
    """Один цикл скрапинга: обход каталога, парсинг, upsert, деактивация."""
    settings = get_settings()
    processed = 0
    failed = 0

    async with create_http_client() as client:
        detail_urls = await _collect_detail_urls(client)
        logger.info("Collected %d detail URLs from catalog", len(detail_urls))

        if not detail_urls:
            logger.warning("No detail URLs found, skipping parse step")
        else:
            for i, detail_url in enumerate(detail_urls):
                await asyncio.sleep(REQUEST_DELAY_SECONDS)

                html = await fetch_page(detail_url, client)
                if html is None:
                    failed += 1
                    continue

                car = parse_detail_page(html, detail_url)
                if car is None:
                    failed += 1
                    continue

                # Сохранение через отдельную сессию для каждого объявления
                # Ошибка в одном не откатывает остальные
                try:
                    async with async_session() as session:
                        repo = CarRepository(session)
                        await repo.upsert_car({
                            "source": "carsensor",
                            "source_id": car.source_id,
                            "brand": car.brand,
                            "model": car.model,
                            "year": car.year,
                            "price": car.price,
                            "color": car.color,
                            "brand_en": translate_brand(car.brand),
                            "model_en": translate_model(car.model),
                            "color_en": translate_color(car.color),
                            "url": car.url,
                        })
                    processed += 1
                except Exception:
                    logger.exception("Failed to upsert car %s", detail_url)
                    failed += 1

                if (i + 1) % 50 == 0:
                    logger.info("Progress: %d/%d processed", i + 1, len(detail_urls))

    async with async_session() as session:
        repo = CarRepository(session)
        deactivated = await repo.deactivate_stale(settings.scraper_inactive_threshold_hours)

    logger.info(
        "Scrape cycle completed: processed=%d, failed=%d, deactivated=%d",
        processed, failed, deactivated,
    )


async def _collect_detail_urls(client) -> list[str]:
    """Обойти страницы каталога и собрать ссылки на детальные страницы."""
    settings = get_settings()
    max_pages = settings.scraper_max_list_pages  # 0 = без ограничения
    all_urls: list[str] = []
    current_url = CATALOG_START_URL
    page_num = 0

    while True:
        page_num += 1
        if max_pages > 0 and page_num > max_pages:
            break

        html = await fetch_page(current_url, client)
        if html is None:
            break

        links = extract_detail_links(html)
        all_urls.extend(links)
        logger.debug("Page %d: found %d detail links", page_num, len(links))

        next_url = get_next_page_url(html, current_url)
        if next_url is None:
            break

        current_url = next_url
        await asyncio.sleep(REQUEST_DELAY_SECONDS)

    # Дедупликация (одна и та же ссылка может быть на нескольких страницах)
    return list(dict.fromkeys(all_urls))
