import html
import logging
import re

from telegram import Update
from telegram.constants import ParseMode
from telegram.error import BadRequest
from telegram.ext import ContextTypes

from app.api.schemas import CarFilter, CarSort, Pagination
from app.database import async_session
from app.services.car_service import CarService
from bot.config import get_bot_settings
from bot.llm import LLMClient

logger = logging.getLogger(__name__)

llm_client = LLMClient()
settings = get_bot_settings()

TELEGRAM_MESSAGE_LIMIT = 4096
MAX_HISTORY = 10  # сообщений (5 обменов user+assistant)

# История диалогов per user (in-memory, теряется при рестарте)
_conversations: dict[int, list[dict]] = {}

START_MESSAGE = (
    "Поиск авто с японского рынка (carsensor.net).\n\n"
    "Напишите что ищете, например:\n"
    "«красная Toyota до 2 млн йен»\n"
    "«BMW X5 2020 года»"
)


_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^\s)]+)\)")
_BARE_URL_RE = re.compile(r"(?<!\()(https?://[^\s)<>]+)")


def format_html(text: str) -> str:
    """Markdown-ссылки и голые URL → HTML <a>, остальной текст экранирован."""
    chunks: list[tuple[str, bool]] = []  # (text, is_link)
    last_end = 0

    # Сначала вытаскиваем Markdown-ссылки [text](url)
    for m in _MD_LINK_RE.finditer(text):
        if m.start() > last_end:
            chunks.append((text[last_end:m.start()], False))
        link_text = m.group(1)
        url = m.group(2)
        chunks.append((f'<a href="{url}">{html.escape(link_text)}</a>', True))
        last_end = m.end()

    if last_end < len(text):
        chunks.append((text[last_end:], False))

    # В не-ссылочных кусках ищем голые URL
    result_parts: list[str] = []
    for chunk_text, is_link in chunks:
        if is_link:
            result_parts.append(chunk_text)
            continue

        inner_last = 0
        for m in _BARE_URL_RE.finditer(chunk_text):
            if m.start() > inner_last:
                result_parts.append(html.escape(chunk_text[inner_last:m.start()]))
            url = m.group(0)
            result_parts.append(f'<a href="{url}">Ссылка</a>')
            inner_last = m.end()

        if inner_last < len(chunk_text):
            result_parts.append(html.escape(chunk_text[inner_last:]))

    return "".join(result_parts)


async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    _conversations.pop(update.effective_user.id, None)
    await update.message.reply_text(START_MESSAGE)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_message = update.message.text
    user_id = update.effective_user.id

    logger.info("Message from user %d: %s", user_id, user_message[:100])

    history = _conversations.get(user_id, [])

    try:
        text = await llm_client.process_message(
            user_message, _search_cars, history=history,
        )

        formatted = format_html(text)

        # Telegram ограничивает сообщение 4096 символами
        if len(formatted) > TELEGRAM_MESSAGE_LIMIT:
            formatted = formatted[: TELEGRAM_MESSAGE_LIMIT - 3] + "..."

        try:
            await update.message.reply_text(
                formatted, parse_mode=ParseMode.HTML, disable_web_page_preview=True,
            )
        except BadRequest:
            logger.warning("HTML parse failed, sending plain text")
            if len(text) > TELEGRAM_MESSAGE_LIMIT:
                text = text[: TELEGRAM_MESSAGE_LIMIT - 3] + "..."
            await update.message.reply_text(text, disable_web_page_preview=True)
    except Exception as e:
        logger.error("Failed to process message from user %d: %s", user_id, e, exc_info=True)
        await update.message.reply_text("Что-то пошло не так, попробуйте ещё раз.")
        return

    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": text})
    _conversations[user_id] = history[-MAX_HISTORY:]


async def _search_cars(arguments: dict) -> dict:
    """Выполнить поиск через CarService, вернуть dict для LLM."""
    sort_by = arguments.pop("sort_by", None) or "price"
    sort_order = arguments.pop("sort_order", None) or "asc"

    # strict mode присылает explicit null — фильтруем
    filters_data = {k: v for k, v in arguments.items() if v is not None}

    car_filter = CarFilter(**filters_data)
    sorting = CarSort(sort_by=sort_by, sort_order=sort_order)
    pagination = Pagination(page=1, page_size=settings.max_results)

    async with async_session() as session:
        service = CarService(session)
        result = await service.search_cars(
            filters=car_filter, sorting=sorting, pagination=pagination,
        )

    return {
        "total_found": result.total,
        "showing": len(result.items),
        "cars": [
            {
                "brand": c.brand_en or c.brand,
                "model": c.model_en or c.model,
                "year": c.year,
                "price": c.price,
                "color": c.color_en or c.color,
                "url": c.url,
            }
            for c in result.items
        ],
    }
