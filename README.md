# Car Listing Service

Сервис для сбора автообъявлений с carsensor.net: API, веб-интерфейс, Telegram-бот.

## Быстрый старт

```bash
cp .env.example .env
# Заполнить TELEGRAM_BOT_TOKEN и OPENAI_API_KEY в .env

docker compose up --build
```

- **Веб-интерфейс:** http://localhost
- **API:** http://localhost:8000/api
- **Логин:** `admin` / `admin`

В БД при старте загружается ~5900 объявлений из seed-фикстуры, так что данные есть сразу.

## Архитектура

```
┌──────────┐     ┌──────────────┐     ┌────────────┐
│ Frontend │────▶│   Backend    │◀────│  Telegram   │
│ (nginx)  │     │  (FastAPI)   │     │    Bot      │
│ :80      │     │  :8000       │     │             │
└──────────┘     └──────┬───────┘     └──────┬──────┘
                        │                    │
                        ▼                    │
                 ┌──────────────┐            │
                 │  PostgreSQL  │◀───────────┘
                 │  :5432       │
                 └──────────────┘
```

**4 Docker-сервиса:**

| Сервис | Описание |
|--------|----------|
| `db` | PostgreSQL 16 |
| `backend` | FastAPI + скрапер (фоновый воркер). Миграции при старте автоматически |
| `frontend` | React SPA → nginx. Проксирует `/api` на backend |
| `bot` | Telegram-бот. Монтирует `./backend` как read-only volume |

## Стек

- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2.0 (async), asyncpg, Alembic, bcrypt, PyJWT
- **Scraper:** httpx, BeautifulSoup4
- **Frontend:** React 18, TypeScript, Vite, Ant Design
- **Bot:** python-telegram-bot, OpenAI API (Function Calling)
- **Infra:** Docker Compose, nginx, uvicorn

## API

Все эндпоинты кроме `/api/login` и `/api/health` требуют JWT-токен в заголовке `Authorization: Bearer <token>`.

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/login` | Авторизация, возвращает JWT |
| GET | `/api/cars` | Список автомобилей с фильтрацией, сортировкой, пагинацией |
| GET | `/api/cars/filter-options` | Уникальные значения для фильтров (бренды, модели, цвета, диапазон годов) |
| GET | `/api/health` | Healthcheck (статус приложения + подключение к БД) |

### Параметры GET /api/cars

| Параметр | Тип | Описание |
|----------|-----|----------|
| `brand` | string | Фильтр по марке (поиск по JP и EN) |
| `model` | string | Фильтр по модели |
| `color` | string | Фильтр по цвету |
| `year_from`, `year_to` | int | Диапазон годов выпуска |
| `price_from`, `price_to` | int | Диапазон цены (JPY) |
| `sort_by` | string | Сортировка: `price`, `year`, `brand`, `model`, `created_at` |
| `sort_order` | string | `asc` / `desc` |
| `page`, `page_size` | int | Пагинация (page_size до 100) |

## Решения за рамками задания

### Перевод JP → EN

Все данные с carsensor.net на японском, включая марки, модели и цвета. Чтобы с этим можно было нормально работать, в таблице `cars` добавлены колонки `brand_en`, `model_en`, `color_en`. Переводы — статические маппинги в `translations.py` (32 бренда, 300+ моделей, извлечение базового цвета из составных японских названий вроде «ライトブルーＭ»). Фильтрация через `OR` по обоим языкам: `brand=Toyota` и `brand=トヨタ` дают одинаковый результат.

### Мягкая деактивация объявлений

Задание описывает upsert, но молчит про объявления, исчезнувшие с сайта. `last_seen_at` обновляется при каждом цикле скрапинга; объявления, не встреченные 72 часа, помечаются `is_active=false`. В API отдаются только активные, но данные не удаляются.

### Двухступенчатый upsert

carsensor.net иногда переопубликует объявление с новым ID, но тем же URL. Простой `ON CONFLICT (source, source_id)` создаст дубль. Поэтому сначала ищем по URL — если нашли запись с другим source_id, обновляем её. Если нет — стандартный `ON CONFLICT DO NOTHING`.

### Динамические фильтры

Отдельный эндпоинт `GET /api/cars/filter-options` отдаёт уникальные бренды, модели (с привязкой к бренду), цвета и диапазон годов из реальных данных. На фронте — Select с поиском вместо текстовых полей; при выборе бренда список моделей сужается.

### Seed-данные

Скрапер работает раз в час — при чистом запуске данных нет. `seed_cars()` загружает ~5900 записей из `seed/cars.json` при пустой таблице. Обновить фикстуру: `docker compose exec backend python -m app.scripts.export_seed`.

### JSON-LD

Парсер берёт данные из `<script type="application/ld+json">` на страницах объявлений, с фолбэком на HTML. Устойчивее к изменениям вёрстки.

### Бот использует код backend напрямую

Бот и backend — разные контейнеры. Вместо дублирования моделей/сервисов или похода в API бот монтирует `./backend` как read-only volume и импортирует `CarService`, `CarRepository` и т.д.

## Структура проекта

```
├── backend/
│   ├── alembic/              # Миграции
│   ├── app/
│   │   ├── api/              # Роутеры, схемы, зависимости
│   │   ├── models/           # SQLAlchemy-модели (User, Car)
│   │   ├── repositories/     # Работа с БД
│   │   ├── services/         # Бизнес-логика (auth, cars)
│   │   ├── scraper/          # Парсер, воркер, HTTP-клиент, переводы
│   │   ├── scripts/          # Утилиты (экспорт seed-данных)
│   │   ├── config.py         # Настройки (pydantic-settings)
│   │   ├── database.py       # Async engine, session factory
│   │   ├── main.py           # FastAPI app, lifespan
│   │   └── seed.py           # Сидинг админа и данных
│   ├── seed/
│   │   └── cars.json         # Фикстура (~5900 объявлений)
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/              # Axios-клиент
│   │   ├── components/       # CarsTable, CarsFilters
│   │   ├── pages/            # LoginPage, CarsPage
│   │   └── utils/            # Auth-утилиты
│   ├── Dockerfile
│   └── nginx.conf
├── bot/
│   └── bot/
│       ├── main.py           # Запуск polling
│       ├── handlers.py       # Обработчики сообщений
│       ├── llm.py            # OpenAI Function Calling
│       └── config.py         # Настройки бота
├── docker-compose.yml
├── .env.example
└── plan/                     # Планы этапов разработки
```

## Переменные окружения

| Переменная | По умолчанию | Описание |
|-----------|-------------|----------|
| `DATABASE_URL` | `postgresql+asyncpg://postgres:postgres@db:5432/car_listing` | Подключение к БД |
| `SECRET_KEY` | `your-secret-key-change-in-production` | Секрет для JWT |
| `ADMIN_USERNAME` | `admin` | Логин администратора |
| `ADMIN_PASSWORD` | `admin` | Пароль администратора |
| `CORS_ORIGINS` | `["http://localhost","http://localhost:5173"]` | Разрешённые origins |
| `SCRAPER_INTERVAL_MINUTES` | `60` | Интервал между циклами скрапинга |
| `SCRAPER_INACTIVE_THRESHOLD_HOURS` | `72` | Через сколько часов деактивировать объявление |
| `SCRAPER_MAX_LIST_PAGES` | `0` | Лимит страниц каталога (0 = все) |
| `SCRAPER_ENABLED` | `true` | Включить/выключить скрапер |
| `TELEGRAM_BOT_TOKEN` | — | Токен Telegram-бота |
| `OPENAI_API_KEY` | — | Ключ OpenAI API |
| `OPENAI_MODEL` | `gpt-4.1-mini` | Модель для Function Calling |

## Telegram-бот

Примеры запросов:
- «Найди белую Toyota до 2 млн йен»
- «А красную?» — бот помнит контекст и уточнит предыдущий запрос
- «BMW 3 серии 2020 года и новее»
- "Find a blue Subaru under 2 million yen"

Бот через OpenAI Function Calling извлекает параметры из текста, запрашивает `CarService` и форматирует ответ на языке пользователя. Помнит контекст диалога (последние 5 обменов). `/start` сбрасывает историю. Ссылки на объявления — кликабельные гиперссылки (HTML-форматирование).
