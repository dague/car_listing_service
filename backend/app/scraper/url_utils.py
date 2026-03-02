from urllib.parse import urlparse, urlunparse


def normalize_car_url(url: str) -> str:
    """
    Нормализовать URL объявления carsensor.
    Убрать трекинг-параметры (STID, TRESSION и др.), оставить каноническую часть.
    """
    parsed = urlparse(url)

    # Для carsensor детальные страницы не содержат значимых query-параметров
    # /usedcar/detail/AU6757636162/index.html — каноническая форма
    clean_url: str = urlunparse((
        parsed.scheme or "https",
        parsed.netloc or "www.carsensor.net",
        parsed.path,
        "",  # params
        "",  # query — убираем все query-параметры
        "",  # fragment
    ))

    return clean_url


def extract_source_id(url: str) -> str | None:
    """
    Извлечь BKKN (source_id) из URL объявления.
    URL формат: /usedcar/detail/AU6757636162/index.html
    """
    parsed = urlparse(url)
    parts: list[str] = [p for p in parsed.path.split("/") if p]

    # Ищем паттерн: usedcar/detail/{BKKN}/...
    for i, part in enumerate(parts):
        if part == "detail" and i + 1 < len(parts):
            return parts[i + 1]

    return None
