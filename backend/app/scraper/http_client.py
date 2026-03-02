import asyncio
import logging

import httpx

logger = logging.getLogger(__name__)

# Задержка между запросами к carsensor (вежливый скрапинг)
REQUEST_DELAY_SECONDS: float = 1.5
MAX_RETRIES: int = 3
RETRY_BACKOFF: list[float] = [1.0, 2.0, 4.0]
REQUEST_TIMEOUT: float = 30.0

# User-Agent — обязательно, carsensor блокирует дефолтные httpx/python UA
USER_AGENT: str = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


async def fetch_page(url: str, client: httpx.AsyncClient) -> str | None:
    """
    Загрузить страницу с retry-логикой.

    Returns:
        HTML-содержимое страницы или None при неудаче.
    """
    for attempt in range(MAX_RETRIES):
        try:
            response = await client.get(
                url,
                timeout=REQUEST_TIMEOUT,
                follow_redirects=True,
            )
            response.raise_for_status()
            return response.text

        except httpx.TimeoutException:
            logger.warning("Timeout fetching %s (attempt %d/%d)", url, attempt + 1, MAX_RETRIES)
        except httpx.HTTPStatusError as e:
            logger.warning(
                "HTTP %d fetching %s (attempt %d/%d)",
                e.response.status_code, url, attempt + 1, MAX_RETRIES,
            )
            # 404 — страница не существует, не ретраить
            if e.response.status_code == 404:
                return None
        except httpx.HTTPError as e:
            logger.warning("Network error fetching %s: %s (attempt %d/%d)", url, e, attempt + 1, MAX_RETRIES)

        if attempt < MAX_RETRIES - 1:
            delay = RETRY_BACKOFF[attempt]
            logger.debug("Retrying in %.1fs...", delay)
            await asyncio.sleep(delay)

    logger.error("Failed to fetch %s after %d attempts", url, MAX_RETRIES)
    return None


def create_http_client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ja,en;q=0.9",
        },
    )
