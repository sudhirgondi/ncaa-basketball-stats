"""In-memory cache with TTL support"""

import hashlib
import json
import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """Cache entry with data and metadata"""

    data: Any
    timestamp: float  # milliseconds
    ttl: int  # milliseconds


class CacheManager:
    """In-memory cache with TTL support"""

    def __init__(self) -> None:
        self._cache: Dict[str, CacheEntry] = {}
        logger.info("Cache manager initialized")

    def _generate_key(self, endpoint: str, params: Dict[str, Any]) -> str:
        """
        Generate cache key from endpoint and parameters

        Args:
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            Cache key string
        """
        # Sort params for consistent hashing
        sorted_params = json.dumps(params, sort_keys=True)
        param_hash = hashlib.md5(sorted_params.encode()).hexdigest()
        return f"{endpoint}:{param_hash}"

    def get(self, endpoint: str, params: Dict[str, Any]) -> Optional[Any]:
        """
        Get cached data if exists and not expired

        Args:
            endpoint: API endpoint path
            params: Query parameters

        Returns:
            Cached data or None if not found/expired
        """
        key = self._generate_key(endpoint, params)

        if key not in self._cache:
            logger.debug(f"Cache miss: {key}")
            return None

        entry = self._cache[key]
        current_time = time.time() * 1000  # Convert to milliseconds

        if current_time - entry.timestamp > entry.ttl:
            logger.debug(f"Cache expired: {key}")
            del self._cache[key]
            return None

        logger.debug(f"Cache hit: {key}")
        return entry.data

    def set(self, endpoint: str, params: Dict[str, Any], data: Any, ttl: int) -> None:
        """
        Store data in cache with TTL

        Args:
            endpoint: API endpoint path
            params: Query parameters
            data: Data to cache
            ttl: Time to live in milliseconds
        """
        key = self._generate_key(endpoint, params)
        entry = CacheEntry(data=data, timestamp=time.time() * 1000, ttl=ttl)
        self._cache[key] = entry
        logger.debug(f"Cached: {key} (TTL: {ttl}ms)")

    def invalidate(self, pattern: Optional[str] = None) -> int:
        """
        Invalidate cache entries matching pattern or all if None

        Args:
            pattern: Pattern to match cache keys (substring match)

        Returns:
            Number of entries invalidated
        """
        if pattern is None:
            count = len(self._cache)
            self._cache.clear()
            logger.info(f"Cleared all cache ({count} entries)")
            return count
        else:
            keys_to_delete = [k for k in self._cache.keys() if pattern in k]
            for key in keys_to_delete:
                del self._cache[key]
            logger.info(f"Invalidated {len(keys_to_delete)} cache entries matching '{pattern}'")
            return len(keys_to_delete)

    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics

        Returns:
            Dictionary with cache statistics
        """
        current_time = time.time() * 1000
        return {
            "total_entries": len(self._cache),
            "entries": [
                {
                    "key": key,
                    "age_ms": int(current_time - entry.timestamp),
                    "ttl_ms": entry.ttl,
                    "expired": (current_time - entry.timestamp) > entry.ttl,
                }
                for key, entry in self._cache.items()
            ],
        }
