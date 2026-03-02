from app.scraper.url_utils import normalize_car_url, extract_source_id


class TestNormalizeUrl:
    def test_removes_query_params(self):
        url = "https://www.carsensor.net/usedcar/detail/AU123/index.html?STID=abc&TRESSION=xyz"
        assert normalize_car_url(url) == "https://www.carsensor.net/usedcar/detail/AU123/index.html"

    def test_preserves_path(self):
        url = "https://www.carsensor.net/usedcar/detail/AU456/index.html"
        assert normalize_car_url(url) == url

    def test_adds_scheme_if_missing(self):
        url = "//www.carsensor.net/usedcar/detail/AU789/index.html"
        result = normalize_car_url(url)
        assert result.startswith("https://")

    def test_strips_fragment(self):
        url = "https://www.carsensor.net/usedcar/detail/AU123/index.html#section"
        assert "#" not in normalize_car_url(url)


class TestExtractSourceId:
    def test_standard_url(self):
        url = "https://www.carsensor.net/usedcar/detail/AU6757636162/index.html"
        assert extract_source_id(url) == "AU6757636162"

    def test_url_with_params(self):
        url = "https://www.carsensor.net/usedcar/detail/AU123/index.html?STID=abc"
        assert extract_source_id(url) == "AU123"

    def test_relative_url(self):
        url = "/usedcar/detail/AU999/index.html"
        assert extract_source_id(url) == "AU999"

    def test_no_detail_in_url(self):
        url = "https://www.carsensor.net/usedcar/index.html"
        assert extract_source_id(url) is None

    def test_catalog_url(self):
        url = "https://www.carsensor.net/usedcar/bTO/index.html"
        assert extract_source_id(url) is None
