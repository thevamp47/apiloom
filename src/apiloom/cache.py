import time
import hashlib
import json
from typing import Any, Optional, Dict
from datetime import datetime, timedelta


class CacheEntry:
    """Represents a single cache entry with TTL support."""

    def __init__(self, data: Any, ttl: Optional[int] = None):
        """
        Initialize a cache entry.

        Args:
            data: The cached data
            ttl: Time to live in seconds (None = no expiration)
        """
        self.data = data
        self.created_at = datetime.now()
        self.ttl = ttl

    def is_expired(self) -> bool:
        """Check if the cache entry has expired."""
        if self.ttl is None:
            return False
        expiry_time = self.created_at + timedelta(seconds=self.ttl)
        return datetime.now() > expiry_time


class ResponseCache:
    """In-memory cache for API responses with TTL support."""

    def __init__(self, default_ttl: Optional[int] = 300):
        """
        Initialize the response cache.

        Args:
            default_ttl: Default time to live in seconds for cached entries (300s = 5 min)
        """
        self._cache: Dict[str, CacheEntry] = {}
        self.default_ttl = default_ttl
        self.hits = 0
        self.misses = 0

    @staticmethod
    def _generate_key(url: str, params: Optional[Dict[str, Any]] = None) -> str:
        """
        Generate a unique cache key from URL and parameters.

        Args:
            url: The API endpoint URL
            params: Optional query parameters

        Returns:
            A unique cache key
        """
        key_data = url
        if params:
            key_data += json.dumps(params, sort_keys=True)
        return hashlib.md5(key_data.encode()).hexdigest()

    def get(self, url: str, params: Optional[Dict[str, Any]] = None) -> Optional[Any]:
        """
        Retrieve a cached response.

        Args:
            url: The API endpoint URL
            params: Optional query parameters

        Returns:
            Cached data if found and not expired, None otherwise
        """
        key = self._generate_key(url, params)
        if key not in self._cache:
            self.misses += 1
            return None

        entry = self._cache[key]
        if entry.is_expired():
            del self._cache[key]
            self.misses += 1
            return None

        self.hits += 1
        return entry.data

    def set(self, url: str, data: Any, params: Optional[Dict[str, Any]] = None, ttl: Optional[int] = None) -> None:
        """
        Cache a response.

        Args:
            url: The API endpoint URL
            data: The response data to cache
            params: Optional query parameters
            ttl: Time to live in seconds (uses default if None)
        """
        key = self._generate_key(url, params)
        cache_ttl = ttl if ttl is not None else self.default_ttl
        self._cache[key] = CacheEntry(data, cache_ttl)

    def clear(self, url: Optional[str] = None, params: Optional[Dict[str, Any]] = None) -> None:
        """
        Clear cache entries.

        Args:
            url: If provided, only clear entries for this URL; if None, clear all
            params: Optional query parameters to match
        """
        if url is None:
            self._cache.clear()
            self.hits = 0
            self.misses = 0
        else:
            key = self._generate_key(url, params)
            self._cache.pop(key, None)

    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.

        Returns:
            Dictionary with cache hits, misses, and hit rate
        """
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": hit_rate,
            "size": len(self._cache),
        }

    def cleanup_expired(self) -> int:
        """
        Remove all expired entries from cache.

        Returns:
            Number of entries removed
        """
        expired_keys = [key for key, entry in self._cache.items() if entry.is_expired()]
        for key in expired_keys:
            del self._cache[key]
        return len(expired_keys)
