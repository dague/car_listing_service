import json
import logging
import re
from dataclasses import dataclass
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from app.scraper.url_utils import normalize_car_url, extract_source_id

logger = logging.getLogger(__name__)

BASE_URL = "https://www.carsensor.net"


@dataclass
class ParsedCar:
    """Результат парсинга одного объявления."""
    source_id: str
    brand: str
    model: str
    year: int
    price: int
    color: str
    url: str


def extract_detail_links(html: str) -> list[str]:
    """
    Извлечь ссылки на детальные страницы из HTML страницы списка.
    Ищем href вида /usedcar/detail/{BKKN}/index.html
    """
    soup = BeautifulSoup(html, "html.parser")
    links: set[str] = set()

    for a_tag in soup.find_all("a", href=True):
        href: str = a_tag["href"]
        if "/usedcar/detail/" in href and "/index.html" in href:
            full_url: str = href if href.startswith("http") else urljoin(BASE_URL + "/", href)
            links.add(normalize_car_url(full_url))

    return list(links)


def parse_detail_page(html: str, page_url: str) -> ParsedCar | None:
    """Извлечь данные из JSON-LD + HTML на детальной странице. None если данные неполные."""
    source_id: str | None = extract_source_id(page_url)
    if source_id is None:
        logger.warning("Could not extract source_id from URL: %s", page_url)
        return None

    soup = BeautifulSoup(html, "html.parser")

    car_data: dict | None = _extract_from_json_ld(soup)

    if car_data is None:
        logger.warning("No JSON-LD data found on page: %s", page_url)
        return None

    brand: str | None = car_data.get("brand")
    model: str | None = car_data.get("model")
    price: int | None = car_data.get("price")
    color: str | None = car_data.get("color")

    # Год отсутствует в JSON-LD на carsensor — извлекаем из HTML
    year: int | None = car_data.get("year") or _extract_year_from_html(soup)

    if not all([brand, model, year, price, color]):
        logger.warning(
            "Incomplete data for %s: brand=%s, model=%s, year=%s, price=%s, color=%s",
            page_url, brand, model, year, price, color,
        )
        return None

    return ParsedCar(
        source_id=source_id,
        brand=brand,
        model=model,
        year=year,
        price=price,
        color=color,
        url=normalize_car_url(page_url),
    )


def get_next_page_url(html: str, current_url: str) -> str | None:
    """
    Найти URL следующей страницы в пагинации.
    Carsensor использует паттерн: index.html, index2.html, index3.html...

    Returns:
        URL следующей страницы или None, если это последняя.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Определить номер текущей страницы из URL
    current_page: int = _extract_page_number(current_url)
    next_page: int = current_page + 1

    # Искать ссылку на следующую страницу
    next_pattern: str = f"index{next_page}.html"
    for a_tag in soup.find_all("a", href=True):
        href: str = a_tag["href"]
        if next_pattern in href:
            # Относительный href ("index2.html") разрешаем от текущего URL страницы
            return href if href.startswith("http") else urljoin(current_url, href)

    return None


def _extract_page_number(url: str) -> int:
    """Извлечь номер страницы из URL. index.html -> 1, index5.html -> 5."""
    match = re.search(r"index(\d+)\.html", url)
    if match:
        return int(match.group(1))
    return 1


def _extract_from_json_ld(soup: BeautifulSoup) -> dict | None:
    """Извлечь данные из JSON-LD script-тега."""
    for script_tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script_tag.string)
        except (json.JSONDecodeError, TypeError):
            continue

        # JSON-LD может быть списком или объектом
        if isinstance(data, list):
            for item in data:
                result = _parse_json_ld_item(item)
                if result is not None:
                    return result
        else:
            result = _parse_json_ld_item(data)
            if result is not None:
                return result

    return None


def _parse_json_ld_item(item: dict) -> dict | None:
    """
    Попытаться извлечь данные авто из одного JSON-LD объекта.

    Carsensor формат:
    - brand: массив [{"name":"ダイハツ"}, {"name":"ムーヴ"}] — [0]=марка, [1]=модель
    - offers: массив [{"price":"1791000", ...}]
    - model: внутренний код (напр. "F007") — не используем
    - name: "ダイハツ ムーヴ 660 RS ..." — полное название
    """
    item_type: str = item.get("@type", "")
    if item_type not in ("Product", "Car", "Vehicle"):
        return None

    # Brand и model из массива brand
    brand: str | None = None
    model: str | None = None
    brand_data = item.get("brand")

    if isinstance(brand_data, list) and len(brand_data) >= 2:
        # Carsensor: [0]=марка, [1]=модель
        brand = brand_data[0].get("name") if isinstance(brand_data[0], dict) else str(brand_data[0])
        model = brand_data[1].get("name") if isinstance(brand_data[1], dict) else str(brand_data[1])
    elif isinstance(brand_data, list) and len(brand_data) == 1:
        brand = brand_data[0].get("name") if isinstance(brand_data[0], dict) else str(brand_data[0])
    elif isinstance(brand_data, dict):
        brand = brand_data.get("name")
    elif brand_data:
        brand = str(brand_data)

    # Fallback для model — из name (убрать марку)
    if model is None:
        name: str | None = item.get("name")
        if name and brand:
            # "ダイハツ ムーヴ 660 RS..." → "ムーヴ 660 RS..."
            model = name.replace(brand, "", 1).strip()
        elif name:
            model = name

    # Цена из offers (массив или объект)
    price: int | None = None
    offers = item.get("offers")
    if isinstance(offers, list) and offers:
        price_str = offers[0].get("price")
        if price_str is not None:
            price = _parse_price(str(price_str))
    elif isinstance(offers, dict):
        price_str = offers.get("price")
        if price_str is not None:
            price = _parse_price(str(price_str))
    if price is None:
        price_str = item.get("price")
        if price_str is not None:
            price = _parse_price(str(price_str))

    color: str | None = item.get("color")

    # Год: vehicleModelDate (если есть в JSON-LD)
    year: int | None = None
    year_str = item.get("vehicleModelDate") or item.get("modelDate")
    if year_str:
        year = _parse_year(str(year_str))

    if not all([brand, model, price]):
        return None

    return {
        "brand": brand,
        "model": model,
        "year": year,
        "price": price,
        "color": color,
    }


def _parse_price(price_str: str) -> int | None:
    """
    Извлечь числовое значение цены из строки.

    Поддерживаемые форматы:
    - '2498000' -> 2498000
    - '249.8万円' -> 2498000 (万 = x10000)
    - '249.8万' -> 2498000
    """
    has_man: bool = "万" in price_str  # 万 = 10000

    cleaned: str = re.sub(r"[^\d.]", "", price_str)
    if not cleaned:
        return None

    try:
        value: float = float(cleaned)
        if has_man:
            return int(value * 10000)
        return int(value)
    except ValueError:
        return None


def _parse_year(year_str: str) -> int | None:
    """Извлечь год из строки. Поддерживает: '2025', '2025(R07)', 'R07'."""
    match = re.search(r"(19|20)\d{2}", year_str)
    if match:
        return int(match.group())
    return None


def _extract_year_from_html(soup: BeautifulSoup) -> int | None:
    """
    Извлечь год из HTML — carsensor не включает год в JSON-LD.
    Ищем: <p class="specWrap__box__title">年式</p> → <p class="specWrap__box__num">2026</p>
    """
    # Способ 1: specWrap блок
    year_title = soup.find("p", class_="specWrap__box__title", string=re.compile("年式"))
    if year_title:
        year_num = year_title.find_next("p", class_="specWrap__box__num")
        if year_num:
            return _parse_year(year_num.get_text(strip=True))

    # Способ 2: таблица спецификаций — <th>年式(初度登録年)</th> <td>2026(R08)</td>
    year_th = soup.find("th", string=re.compile("年式"))
    if year_th:
        year_td = year_th.find_next("td")
        if year_td:
            return _parse_year(year_td.get_text(strip=True))

    return None
