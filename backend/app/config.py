from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/car_listing"

    # Auth
    secret_key: str = "your-secret-key-change-in-production"
    admin_username: str = "admin"
    admin_password: str = "admin"
    jwt_expire_hours: int = 24

    # CORS
    cors_origins: list[str] = ["http://localhost", "http://localhost:5173"]

    # Scraper
    scraper_interval_minutes: int = 60
    scraper_inactive_threshold_hours: int = 72
    scraper_max_list_pages: int = 0  # 0 = без ограничения, обходить все страницы каталога
    scraper_enabled: bool = True  # False для тестов — не запускать воркер в lifespan

    # Telegram
    telegram_bot_token: str = ""

    # OpenAI
    openai_api_key: str = ""

    model_config = {"env_file": ".env"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
