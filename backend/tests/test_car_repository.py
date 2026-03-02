import pytest
from datetime import datetime, UTC, timedelta

from app.api.schemas import CarFilter, CarSort, Pagination
from app.repositories.car_repository import CarRepository


def _car_data(source_id="AU0001", brand="Toyota", model="Camry",
              year=2020, price=2000000, color="White",
              brand_en="Toyota", model_en="Camry", color_en="White",
              url=None) -> dict:
    if url is None:
        url = f"https://www.carsensor.net/usedcar/detail/{source_id}/index.html"
    return {
        "source": "carsensor", "source_id": source_id,
        "brand": brand, "model": model, "year": year,
        "price": price, "color": color,
        "brand_en": brand_en, "model_en": model_en, "color_en": color_en,
        "url": url,
    }


@pytest.mark.asyncio
class TestUpsert:
    async def test_insert_new(self, db_session):
        repo = CarRepository(db_session)
        car = await repo.upsert_car(_car_data())
        assert car.id is not None
        assert car.brand == "Toyota"
        assert car.is_active is True

    async def test_no_duplicate_on_repeat(self, db_session):
        """Повторный upsert с тем же source_id не создаёт дубль."""
        repo = CarRepository(db_session)
        car1 = await repo.upsert_car(_car_data(price=2000000))
        car2 = await repo.upsert_car(_car_data(price=2500000))
        assert car1.id == car2.id
        await db_session.refresh(car2)
        assert car2.price == 2500000

    async def test_url_dedup_different_source_id(self, db_session):
        """Запись с тем же URL, но другим source_id — дедупликация."""
        repo = CarRepository(db_session)
        url = "https://www.carsensor.net/usedcar/detail/AU0000000001/index.html"

        old = await repo.upsert_car(_car_data(source_id="OLD_ID", url=url))
        new = await repo.upsert_car(_car_data(source_id="NEW_ID", url=url, price=3000000))
        assert new.id == old.id
        assert new.source_id == "NEW_ID"
        assert new.price == 3000000


@pytest.mark.asyncio
class TestFilters:
    async def _seed(self, db_session):
        repo = CarRepository(db_session)
        await repo.upsert_car(_car_data(
            "AU01", "トヨタ", "カムリ", 2020, 2000000, "白",
            brand_en="Toyota", model_en="Camry", color_en="White",
        ))
        await repo.upsert_car(_car_data(
            "AU02", "トヨタ", "RAV4", 2022, 3000000, "黒",
            brand_en="Toyota", model_en="RAV4", color_en="Black",
        ))
        await repo.upsert_car(_car_data(
            "AU03", "BMW", "X5", 2021, 5000000, "白",
            brand_en="BMW", model_en="X5", color_en="White",
        ))
        return repo

    async def test_ilike_brand_en(self, db_session):
        """Поиск по английскому названию находит записи с японским brand."""
        repo = await self._seed(db_session)
        cars, total = await repo.get_cars(
            CarFilter(brand="toyota"), CarSort(), Pagination(),
        )
        assert total == 2
        assert all(c.brand_en == "Toyota" for c in cars)

    async def test_ilike_brand_jp(self, db_session):
        """Поиск по японскому названию тоже работает (OR-фильтр)."""
        repo = await self._seed(db_session)
        cars, total = await repo.get_cars(
            CarFilter(brand="トヨタ"), CarSort(), Pagination(),
        )
        assert total == 2

    async def test_ilike_case_insensitive(self, db_session):
        """Фильтр регистронезависимый: 'bmw' находит 'BMW'."""
        repo = await self._seed(db_session)
        cars, total = await repo.get_cars(
            CarFilter(brand="bmw"), CarSort(), Pagination(),
        )
        assert total == 1

    async def test_year_range(self, db_session):
        repo = await self._seed(db_session)
        cars, total = await repo.get_cars(
            CarFilter(year_from=2021, year_to=2022), CarSort(), Pagination(),
        )
        assert total == 2
        assert all(2021 <= c.year <= 2022 for c in cars)

    async def test_price_range(self, db_session):
        repo = await self._seed(db_session)
        cars, total = await repo.get_cars(
            CarFilter(price_from=2500000, price_to=5000000), CarSort(), Pagination(),
        )
        assert total == 2

    async def test_combined_filters(self, db_session):
        repo = await self._seed(db_session)
        cars, total = await repo.get_cars(
            CarFilter(brand="Toyota", price_to=2500000), CarSort(), Pagination(),
        )
        assert total == 1
        assert cars[0].model == "カムリ"

    async def test_ilike_special_chars(self, db_session):
        """Спецсимволы % и _ в фильтре экранируются, не ломают запрос."""
        repo = CarRepository(db_session)
        await repo.upsert_car(_car_data("AU99", brand="100% Test_Brand"))
        cars, total = await repo.get_cars(
            CarFilter(brand="100%"), CarSort(), Pagination(),
        )
        assert total == 1


@pytest.mark.asyncio
class TestSortingAndPagination:
    async def test_stable_sort(self, db_session):
        """Одинаковые значения — порядок стабилен (вторичная сортировка по id)."""
        repo = CarRepository(db_session)
        for i in range(5):
            await repo.upsert_car(_car_data(f"AU_SORT_{i}", price=1000000))

        page1, _ = await repo.get_cars(
            CarFilter(), CarSort(sort_by="price", sort_order="asc"),
            Pagination(page=1, page_size=3),
        )
        page2, _ = await repo.get_cars(
            CarFilter(), CarSort(sort_by="price", sort_order="asc"),
            Pagination(page=2, page_size=3),
        )

        all_ids = [c.id for c in page1] + [c.id for c in page2]
        assert len(all_ids) == len(set(all_ids)), "Дубли между страницами"

    async def test_sort_by_year_desc(self, db_session):
        repo = CarRepository(db_session)
        for year in [2018, 2022, 2020]:
            await repo.upsert_car(_car_data(f"AU_Y{year}", year=year))

        cars, _ = await repo.get_cars(
            CarFilter(), CarSort(sort_by="year", sort_order="desc"), Pagination(),
        )
        years = [c.year for c in cars]
        assert years == sorted(years, reverse=True)


@pytest.mark.asyncio
class TestDeactivateStale:
    async def test_deactivates_old_records(self, db_session):
        repo = CarRepository(db_session)
        car = await repo.upsert_car(_car_data())

        car.last_seen_at = datetime.now(UTC).replace(tzinfo=None) - timedelta(hours=100)
        await db_session.commit()

        deactivated = await repo.deactivate_stale(threshold_hours=72)
        assert deactivated == 1

        await db_session.refresh(car)
        assert car.is_active is False

    async def test_keeps_recent_records(self, db_session):
        repo = CarRepository(db_session)
        await repo.upsert_car(_car_data())

        deactivated = await repo.deactivate_stale(threshold_hours=72)
        assert deactivated == 0
