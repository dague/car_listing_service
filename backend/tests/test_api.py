import pytest
from httpx import AsyncClient


def _car_data(source_id, brand, model, year, price, color,
              brand_en=None, model_en=None, color_en=None) -> dict:
    return {
        "source": "carsensor", "source_id": source_id,
        "brand": brand, "model": model, "year": year,
        "price": price, "color": color,
        "brand_en": brand_en, "model_en": model_en, "color_en": color_en,
        "url": f"https://www.carsensor.net/usedcar/detail/{source_id}/index.html",
    }


@pytest.mark.asyncio
class TestLogin:
    async def test_login_success(self, api_client: AsyncClient):
        resp = await api_client.post("/api/login", json={
            "username": "admin", "password": "admin",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    async def test_login_wrong_password(self, api_client: AsyncClient):
        resp = await api_client.post("/api/login", json={
            "username": "admin", "password": "wrong",
        })
        assert resp.status_code == 401

    async def test_login_unknown_user(self, api_client: AsyncClient):
        resp = await api_client.post("/api/login", json={
            "username": "nobody", "password": "whatever",
        })
        assert resp.status_code == 401


@pytest.mark.asyncio
class TestCarsEndpoint:
    async def test_cars_without_token(self, api_client: AsyncClient):
        resp = await api_client.get("/api/cars")
        assert resp.status_code == 401

    async def test_cars_empty_db(self, api_client: AsyncClient, auth_token: str):
        resp = await api_client.get(
            "/api/cars",
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["items"] == []
        assert data["total"] == 0
        assert data["page"] == 1

    async def test_cars_pagination(self, api_client: AsyncClient, auth_token: str, db_session):
        from app.repositories.car_repository import CarRepository
        repo = CarRepository(db_session)
        for i in range(25):
            await repo.upsert_car({
                "source": "carsensor", "source_id": f"AU{i:010d}",
                "brand": "トヨタ", "model": "カムリ", "year": 2020,
                "price": 1000000 + i * 10000, "color": "白",
                "brand_en": "Toyota", "model_en": "Camry", "color_en": "White",
                "url": f"https://www.carsensor.net/usedcar/detail/AU{i:010d}/index.html",
            })

        headers = {"Authorization": f"Bearer {auth_token}"}

        resp = await api_client.get("/api/cars?page=1&page_size=10", headers=headers)
        data = resp.json()
        assert len(data["items"]) == 10
        assert data["total"] == 25
        assert data["pages"] == 3

        resp = await api_client.get("/api/cars?page=3&page_size=10", headers=headers)
        data = resp.json()
        assert len(data["items"]) == 5

    async def test_cars_filter_brand(self, api_client: AsyncClient, auth_token: str, db_session):
        from app.repositories.car_repository import CarRepository
        repo = CarRepository(db_session)
        await repo.upsert_car({
            "source": "carsensor", "source_id": "AU0001",
            "brand": "トヨタ", "model": "カムリ", "year": 2020,
            "price": 2000000, "color": "白",
            "brand_en": "Toyota", "model_en": "Camry", "color_en": "White",
            "url": "https://www.carsensor.net/usedcar/detail/AU0001/index.html",
        })
        await repo.upsert_car({
            "source": "carsensor", "source_id": "AU0002",
            "brand": "BMW", "model": "X5", "year": 2021,
            "price": 5000000, "color": "黒",
            "brand_en": "BMW", "model_en": "X5", "color_en": "Black",
            "url": "https://www.carsensor.net/usedcar/detail/AU0002/index.html",
        })

        headers = {"Authorization": f"Bearer {auth_token}"}

        resp = await api_client.get("/api/cars?brand=toyota", headers=headers)
        data = resp.json()
        assert data["total"] == 1
        assert data["items"][0]["brand_en"] == "Toyota"

    async def test_cars_sort_by_price(self, api_client: AsyncClient, auth_token: str, db_session):
        from app.repositories.car_repository import CarRepository
        repo = CarRepository(db_session)
        for i, price in enumerate([3000000, 1000000, 2000000]):
            await repo.upsert_car({
                "source": "carsensor", "source_id": f"AUs{i}",
                "brand": "ホンダ", "model": "シビック", "year": 2020,
                "price": price, "color": "赤",
                "brand_en": "Honda", "model_en": "Civic", "color_en": "Red",
                "url": f"https://www.carsensor.net/usedcar/detail/AUs{i}/index.html",
            })

        headers = {"Authorization": f"Bearer {auth_token}"}

        resp = await api_client.get("/api/cars?sort_by=price&sort_order=asc", headers=headers)
        prices = [item["price"] for item in resp.json()["items"]]
        assert prices == sorted(prices)

    async def test_cars_invalid_sort_by(self, api_client: AsyncClient, auth_token: str):
        headers = {"Authorization": f"Bearer {auth_token}"}
        resp = await api_client.get("/api/cars?sort_by=nonexistent", headers=headers)
        assert resp.status_code == 422


@pytest.mark.asyncio
class TestFilterOptions:
    async def test_without_token(self, api_client: AsyncClient):
        resp = await api_client.get("/api/cars/filter-options")
        assert resp.status_code == 401

    async def test_returns_options(self, api_client: AsyncClient, auth_token: str, db_session):
        from app.repositories.car_repository import CarRepository
        repo = CarRepository(db_session)
        await repo.upsert_car(_car_data(
            "AU_FO1", "トヨタ", "カムリ", 2020, 2000000, "白",
            brand_en="Toyota", model_en="Camry", color_en="White",
        ))
        await repo.upsert_car(_car_data(
            "AU_FO2", "BMW", "X5", 2023, 5000000, "黒",
            brand_en="BMW", model_en="X5", color_en="Black",
        ))

        headers = {"Authorization": f"Bearer {auth_token}"}
        resp = await api_client.get("/api/cars/filter-options", headers=headers)
        assert resp.status_code == 200
        data = resp.json()

        brand_values = [b["value"] for b in data["brands"]]
        assert "Toyota" in brand_values
        assert "BMW" in brand_values
        assert data["year_min"] <= 2020
        assert data["year_max"] >= 2023
