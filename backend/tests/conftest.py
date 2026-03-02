import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.config import get_settings
from app.database import Base, get_session
from app.main import app
from app.seed import seed_admin

settings = get_settings()

test_engine = create_async_engine(settings.database_url, echo=False)
TestSession = async_sessionmaker(test_engine, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session", loop_scope="session", autouse=True)
async def setup_db():
    """Создать таблицы один раз на всю сессию тестов."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestSession() as session:
        await seed_admin(session=session)

    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await test_engine.dispose()


@pytest_asyncio.fixture
async def db_session() -> AsyncSession:
    """
    Чистая сессия на каждый тест.
    После теста — truncate cars, изоляция данных без savepoint-хаков.
    """
    session = AsyncSession(test_engine, expire_on_commit=False)
    yield session
    await session.close()

    async with test_engine.begin() as conn:
        await conn.execute(text("TRUNCATE TABLE cars RESTART IDENTITY CASCADE"))


@pytest_asyncio.fixture
async def api_client(db_session: AsyncSession) -> AsyncClient:
    """httpx-клиент с подменённой сессией БД."""

    async def override_session():
        yield db_session

    app.dependency_overrides[get_session] = override_session

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def auth_token(api_client: AsyncClient) -> str:
    """JWT-токен для тестов защищённых эндпоинтов."""
    response = await api_client.post("/api/login", json={
        "username": "admin", "password": "admin",
    })
    return response.json()["access_token"]
