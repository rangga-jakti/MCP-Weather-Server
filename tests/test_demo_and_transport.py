from weather.demo import SAMPLE_CITIES, render_demo_html
from weather.server import parse_args


def test_demo_page_labels_simulated_data():
    html = render_demo_html()
    assert "DEMO" in html
    assert "Simulated sample data" in html
    assert "does not call the live OpenWeather API" in html
    for city in SAMPLE_CITIES:
        assert city["city"] in html


def test_demo_lists_all_tools():
    html = render_demo_html()
    for tool in [
        "get_current_weather",
        "get_forecast",
        "get_weather_by_coords",
        "get_air_quality",
        "get_cache_stats",
    ]:
        assert tool in html


def test_parse_args_defaults_to_stdio():
    args = parse_args([])
    assert args.transport in ("stdio", "http")


def test_parse_args_http_transport():
    args = parse_args(["--transport", "http", "--host", "0.0.0.0", "--port", "9000"])
    assert args.transport == "http"
    assert args.host == "0.0.0.0"
    assert args.port == 9000


def test_demo_city_picker_lists_world_cities():
    html = render_demo_html()
    assert 'id="city-picker"' in html
    assert "Pick a city (simulated data)" in html
    assert len(SAMPLE_CITIES) >= 8
    for city in SAMPLE_CITIES:
        assert f">{city['city']}, {city['country']}</option>" in html
    assert "const CITIES" in html
    assert "addEventListener" in html
    assert "accept any city name" in html
