"""Tests for cache manager"""

import time
import pytest
from ncaa_mcp_server.cache import CacheManager


def test_cache_set_and_get():
    """Test basic cache set and get operations"""
    cache = CacheManager()
    test_data = {"key": "value", "number": 42}

    cache.set("test-endpoint", {"param": "value"}, test_data, 10000)
    result = cache.get("test-endpoint", {"param": "value"})

    assert result == test_data


def test_cache_miss():
    """Test cache miss returns None"""
    cache = CacheManager()
    result = cache.get("nonexistent", {})

    assert result is None


def test_cache_expiration():
    """Test that expired cache entries are not returned"""
    cache = CacheManager()
    test_data = {"data": "test"}

    # Set cache with 100ms TTL
    cache.set("test", {}, test_data, 100)

    # Should be available immediately
    assert cache.get("test", {}) == test_data

    # Wait for expiration
    time.sleep(0.15)

    # Should be expired
    assert cache.get("test", {}) is None


def test_cache_different_params():
    """Test that different parameters create different cache entries"""
    cache = CacheManager()

    cache.set("endpoint", {"param": "value1"}, {"data": "first"}, 10000)
    cache.set("endpoint", {"param": "value2"}, {"data": "second"}, 10000)

    assert cache.get("endpoint", {"param": "value1"}) == {"data": "first"}
    assert cache.get("endpoint", {"param": "value2"}) == {"data": "second"}


def test_cache_invalidate_all():
    """Test invalidating all cache entries"""
    cache = CacheManager()

    cache.set("endpoint1", {}, {"data": "1"}, 10000)
    cache.set("endpoint2", {}, {"data": "2"}, 10000)

    count = cache.invalidate()

    assert count == 2
    assert cache.get("endpoint1", {}) is None
    assert cache.get("endpoint2", {}) is None


def test_cache_invalidate_pattern():
    """Test invalidating cache entries by pattern"""
    cache = CacheManager()

    cache.set("stats/team/game-box", {}, {"data": "team"}, 10000)
    cache.set("stats/player/game-box", {}, {"data": "player"}, 10000)
    cache.set("entities/teams", {}, {"data": "teams"}, 10000)

    count = cache.invalidate("stats/team")

    assert count == 1
    assert cache.get("stats/team/game-box", {}) is None
    assert cache.get("stats/player/game-box", {}) == {"data": "player"}
    assert cache.get("entities/teams", {}) == {"data": "teams"}


def test_cache_stats():
    """Test cache statistics retrieval"""
    cache = CacheManager()

    cache.set("endpoint1", {}, {"data": "1"}, 5000)
    cache.set("endpoint2", {}, {"data": "2"}, 10000)

    stats = cache.get_stats()

    assert stats["total_entries"] == 2
    assert len(stats["entries"]) == 2
    assert all("key" in entry for entry in stats["entries"])
    assert all("age_ms" in entry for entry in stats["entries"])
    assert all("ttl_ms" in entry for entry in stats["entries"])
