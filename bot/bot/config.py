from functools import lru_cache

from pydantic_settings import BaseSettings


class BotSettings(BaseSettings):
    telegram_bot_token: str
    openai_api_key: str
    openai_model: str = "gpt-4.1-mini"
    max_results: int = 10

    model_config = {"env_file": ".env"}


@lru_cache
def get_bot_settings() -> BotSettings:
    return BotSettings()
