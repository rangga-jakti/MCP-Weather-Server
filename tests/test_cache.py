import time

import httpx
import respx

from weather.cache import TTLCache
from weather.client import OpenWeatherClient


def test_cache_hit_and_miss_stats():
    cache = TTLCache(ttl_seconds=60)
    assert cache.get("missing") is None
    cache.set("k", 42)
    assert cache.get("k") == 42
    stats = cache.stats()
    assert stats["hits"] == 1
    assert stats["misses"] == 1
    assert stats["entries"] == 1


def test_cache_entry_expires():
    cache = TTLCache(ttl_seconds=0.05)
    cache.set("k", "v")
    time.sleep(0.07)
    assert cache.get("k") is None


def test_cache_disabled_with_zero_ttl():
    cache = TTLCache(ttl_seconds=0)
    cache.set("k", "v")
    assert cache.get("k") is None
    assert cache.stats()["entries"] == 0


def test_cache_evicts_oldest():
    cache = TTLCache(ttl_seconds=60, max_entries=2)
    cache.set("a", 1)
    cache.set("b", 2)
    cache.set("c", 3)
    assert cache.get("a") is None
    assert cache.get("c") == 3


@respx.mock
async def test_client_caches_current_weather(mock_current_response):
    route = respx.get("https://api.openweathermap.org/data/2.5/weather").mock(
        return_value=httpx.Response(200, json=mock_current_response)
    )
    client = OpenWeatherClient(
        api_key="test-key",
        base_url="https://api.openweathermap.org/data/2.5",
        units="metric",
        cache=TTLCache(ttl_seconds=60),
    )
    first = await client.get_current_weather("Jakarta")
    second = await client.get_current_weather(" jakarta ")
    assert first.city == second.city == "Jakarta"
    assert route.call_count == 1
    assert client.cache.stats()["hits"] == 1
