import json
import logging
from typing import Any, Callable, Awaitable

from openai import AsyncOpenAI

from bot.config import get_bot_settings

logger = logging.getLogger(__name__)

MAX_ITERATIONS = 3

SYSTEM_PROMPT: str = """Ты — помощник по поиску автомобилей с японского рынка (carsensor.net).

База поддерживает поиск на английском и японском. При вызове search_cars предпочитай английские названия марок, моделей и цветов, но японские тоже сработают.

Отвечай на том же языке, на котором написал пользователь.

Доступные фильтры: марка, модель, цвет, год выпуска (от/до), цена (от/до).
Недоступные параметры: тип кузова, пробег, объём двигателя, КПП, привод и любые другие характеристики.
Если пользователь просит фильтровать по недоступному параметру — честно сообщи, что такого фильтра нет, выполни поиск по доступным параметрам и предупреди, что результаты нужно проверить самостоятельно по ссылкам на объявления. Не делай утверждений о характеристиках, которых нет в результатах поиска (тип кузова, пробег и т.д.) — ты не знаешь, минивэн это или седан. Не предлагай уточнить поиск по недоступным параметрам.

Правила:
- Цены в японских йенах (JPY). «2 млн» = 2000000, «500 тысяч» = 500000
- Если параметр не указан — передавай null
- Если запрос не связан с поиском авто — отвечай текстом без вызова search_cars
- Форматируй цены с разделителями и символом ¥
- Если результатов нет — предложи расширить фильтры
- Если показываешь не все результаты — укажи сколько из скольких (например «10 из 45»)
- Ответ должен быть компактным, не больше 3000 символов
- У тебя есть история диалога — используй предыдущие сообщения для понимания контекста
- Ссылки на объявления оформляй как Markdown: [Ссылка](url). Не дублируй URL текстом"""

SEARCH_CARS_TOOL: dict = {
    "type": "function",
    "name": "search_cars",
    "description": (
        "Search for car listings from Japanese market (carsensor.net). "
        "Supports English and Japanese for brand, model, and color. "
        "Prices are in Japanese Yen (JPY). "
        "String filters are case-insensitive partial matches."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "brand": {
                "type": ["string", "null"],
                "description": "Car brand (e.g. Toyota, Honda, Nissan, BMW, Mazda, Subaru, Mercedes-Benz)",
            },
            "model": {
                "type": ["string", "null"],
                "description": "Car model name (e.g. Prius, Fit, Note, X5, Civic, Crown)",
            },
            "color": {
                "type": ["string", "null"],
                "description": (
                    "Car color (e.g. White, Black, Silver, Red, Blue, "
                    "Brown, Gold, Green, Orange, Beige, Gray, Yellow, Purple, Pink)"
                ),
            },
            "year_from": {
                "type": ["integer", "null"],
                "description": "Minimum year of manufacture (inclusive)",
            },
            "year_to": {
                "type": ["integer", "null"],
                "description": "Maximum year of manufacture (inclusive)",
            },
            "price_from": {
                "type": ["integer", "null"],
                "description": "Minimum price in JPY (inclusive). 1 million yen = 1000000",
            },
            "price_to": {
                "type": ["integer", "null"],
                "description": "Maximum price in JPY (inclusive). 2 million yen = 2000000",
            },
            "sort_by": {
                "type": ["string", "null"],
                "description": "Sort field: price, year, brand, model, created_at. Default: price",
                "enum": ["price", "year", "brand", "model", "created_at", None],
            },
            "sort_order": {
                "type": ["string", "null"],
                "description": "Sort direction: asc or desc. Default: asc",
                "enum": ["asc", "desc", None],
            },
        },
        "required": [
            "brand", "model", "color", "year_from", "year_to",
            "price_from", "price_to", "sort_by", "sort_order",
        ],
        "additionalProperties": False,
    },
    "strict": True,
}


class LLMClient:
    def __init__(self) -> None:
        settings = get_bot_settings()
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)
        self._model = settings.openai_model

    async def process_message(
        self,
        user_message: str,
        search_handler: Callable[[dict], Awaitable[dict]],
        history: list[dict] | None = None,
    ) -> str:
        context: list[Any] = [
            {"role": "developer", "content": SYSTEM_PROMPT},
        ]
        if history:
            context.extend(history)
        context.append({"role": "user", "content": user_message})
        return await self._iterate(
            context, search_handler, iteration=0,
        )

    async def _iterate(
        self,
        context: list[Any],
        search_handler: Callable[[dict], Awaitable[dict]],
        iteration: int,
    ) -> str:
        if iteration >= MAX_ITERATIONS:
            logger.warning("Max iterations reached (%d)", MAX_ITERATIONS)
            return "Не удалось найти результат, попробуйте уточнить запрос."

        response = await self._client.responses.create(
            model=self._model,
            input=context,
            tools=[SEARCH_CARS_TOOL],
            tool_choice="auto",
            temperature=0.3,
        )

        function_calls = []
        text_response = ""
        for item in response.output:
            if item.type == "function_call":
                function_calls.append(item)
            elif hasattr(item, "content"):
                for part in item.content:
                    if hasattr(part, "text"):
                        text_response += part.text

        if not function_calls:
            return text_response or "Не удалось найти результат, попробуйте уточнить запрос."

        # Весь response.output нужен в контексте — OpenAI ожидает свои function_call items
        for output_item in response.output:
            context.append(output_item)

        # Выполняем все function calls и добавляем output для каждого
        for fc in function_calls:
            result = await self._execute_function_call(fc, search_handler)
            context.append({
                "type": "function_call_output",
                "call_id": fc.call_id,
                "output": json.dumps(result, ensure_ascii=False),
            })

        return await self._iterate(context, search_handler, iteration + 1)

    async def _execute_function_call(
        self,
        function_call: Any,
        search_handler: Callable[[dict], Awaitable[dict]],
    ) -> dict:
        if function_call.name != "search_cars":
            logger.warning("Unknown function: %s", function_call.name)
            return {"error": f"Unknown function: {function_call.name}"}

        arguments = self._parse_arguments(function_call)
        if arguments is None:
            return {"error": "Failed to parse function arguments"}

        logger.info("search_cars(%s)", json.dumps(arguments, ensure_ascii=False))

        try:
            return await search_handler(arguments)
        except Exception as e:
            logger.error("search_handler failed: %s", e, exc_info=True)
            return {"error": "Search failed"}

    @staticmethod
    def _parse_arguments(function_call: Any) -> dict | None:
        try:
            if isinstance(function_call.arguments, str):
                return json.loads(function_call.arguments)
            if isinstance(function_call.arguments, dict):
                return function_call.arguments
            return None
        except json.JSONDecodeError as e:
            logger.error("JSON parse error for %s: %s", function_call.name, e)
            return None
