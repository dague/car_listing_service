import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from bot.llm import LLMClient


def _make_function_call(name="search_cars", arguments=None):
    if arguments is None:
        arguments = '{"brand": "Toyota", "price_to": 2000000}'
    return SimpleNamespace(name=name, arguments=arguments, call_id="call_test_123")


class TestParseArguments:
    def test_parse_json_string(self):
        fc = _make_function_call(arguments='{"brand": "BMW", "year_from": 2020}')
        result = LLMClient._parse_arguments(fc)
        assert result == {"brand": "BMW", "year_from": 2020}

    def test_parse_dict(self):
        fc = _make_function_call(arguments={"brand": "Toyota"})
        result = LLMClient._parse_arguments(fc)
        assert result == {"brand": "Toyota"}

    def test_parse_invalid_json(self):
        fc = _make_function_call(arguments="not json at all")
        result = LLMClient._parse_arguments(fc)
        assert result is None

    def test_parse_empty_string(self):
        fc = _make_function_call(arguments="")
        result = LLMClient._parse_arguments(fc)
        assert result is None

    def test_parse_null_arguments(self):
        fc = SimpleNamespace(name="search_cars", arguments=None, call_id="call_test")
        result = LLMClient._parse_arguments(fc)
        assert result is None

    def test_parse_with_nulls(self):
        """strict mode: все поля present, незаданные = null."""
        args = json.dumps({
            "brand": "BMW", "model": None, "color": None,
            "year_from": None, "year_to": None,
            "price_from": None, "price_to": 2000000,
            "sort_by": "price", "sort_order": "desc",
        })
        fc = _make_function_call(arguments=args)
        result = LLMClient._parse_arguments(fc)
        assert result["brand"] == "BMW"
        assert result["model"] is None
        assert result["price_to"] == 2000000
        assert result["sort_by"] == "price"


@pytest.mark.asyncio
class TestExecuteFunctionCall:
    async def test_search_cars_success(self):
        client = LLMClient.__new__(LLMClient)
        handler = AsyncMock(return_value={"total_found": 5, "cars": []})

        fc = _make_function_call(arguments='{"brand": "Toyota"}')
        result = await client._execute_function_call(fc, handler)

        handler.assert_called_once_with({"brand": "Toyota"})
        assert result["total_found"] == 5

    async def test_unknown_function(self):
        client = LLMClient.__new__(LLMClient)
        handler = AsyncMock()

        fc = _make_function_call(name="delete_everything")
        result = await client._execute_function_call(fc, handler)

        handler.assert_not_called()
        assert "error" in result

    async def test_handler_exception(self):
        client = LLMClient.__new__(LLMClient)
        handler = AsyncMock(side_effect=RuntimeError("DB down"))

        fc = _make_function_call()
        result = await client._execute_function_call(fc, handler)

        assert "error" in result
