import time
import hashlib
import json
from typing import Any, Callable, Dict, Optional, TypeVar
from functools import wraps
from datetime import datetime, timedelta

T = TypeVar('T')


class ResponseCache:
    """In-memory cache for API responses with TTL support."""
    
    def __init__(self, default_ttl: int = 3600):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
    
    def _generate_key(self, url: str, params: Optional[Dict] = None) -> str:
        """Generate cache key from URL and parameters."""
        key_data = f"{url}:{json.dumps(params or {}, sort_keys=True)}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, url: str, params: Optional[Dict] = None) -> Optional[Any]:
        """Retrieve cached response if valid and not expired."""
        key = self._generate_key(url, params)
        if key not in self.cache:
            return None
        
        entry = self.cache[key]
        if datetime.now() > entry['expires_at']:
            del self.cache[key]
            return None
        
        return entry['data']
    
    def set(self, url: str, data: Any, params: Optional[Dict] = None, ttl: Optional[int] = None) -> None:
        """Store response in cache with TTL."""
        key = self._generate_key(url, params)
        ttl = ttl or self.default_ttl
        self.cache[key] = {
            'data': data,
            'expires_at': datetime.now() + timedelta(seconds=ttl),
            'created_at': datetime.now()
        }
    
    def clear(self) -> None:
        """Clear all cached entries."""
        self.cache.clear()
    
    def cleanup_expired(self) -> int:
        """Remove expired entries and return count of removed items."""
        now = datetime.now()
        expired_keys = [k for k, v in self.cache.items() if now > v['expires_at']]
        for key in expired_keys:
            del self.cache[key]
        return len(expired_keys)


class RetryStrategy:
    """Configurable retry strategy with exponential backoff."""
    
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0, max_delay: float = 60.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
    
    def calculate_delay(self, attempt: int) -> float:
        """Calculate exponential backoff delay for given attempt number."""
        delay = self.base_delay * (2 ** attempt)
        return min(delay, self.max_delay)
    
    def execute(self, func: Callable[..., T], *args, **kwargs) -> T:
        """Execute function with retry logic."""
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                if attempt < self.max_retries:
                    delay = self.calculate_delay(attempt)
                    time.sleep(delay)
                continue
        
        raise last_exception


class ResponseHandler:
    """Unified handler for API responses with caching and retry logic."""
    
    def __init__(self, cache: Optional[ResponseCache] = None, retry_strategy: Optional[RetryStrategy] = None):
        self.cache = cache or ResponseCache()
        self.retry_strategy = retry_strategy or RetryStrategy()
    
    def cached_request(self, func: Callable[..., T], url: str, use_cache: bool = True, 
                      cache_ttl: Optional[int] = None, *args, **kwargs) -> T:
        """Execute request with optional caching and retry logic."""
        if use_cache:
            cached_result = self.cache.get(url, kwargs.get('params'))
            if cached_result is not None:
                return cached_result
        
        result = self.retry_strategy.execute(func, url, *args, **kwargs)
        
        if use_cache:
            self.cache.set(url, result, kwargs.get('params'), cache_ttl)
        
        return result
    
    def with_retry(self, func: Callable[..., T]) -> Callable[..., T]:
        """Decorator to apply retry logic to a function."""
        @wraps(func)
        def wrapper(*args, **kwargs) -> T:
            return self.retry_strategy.execute(func, *args, **kwargs)
        return wrapper
    
    def with_cache(self, ttl: Optional[int] = None) -> Callable:
        """Decorator to apply caching to a function."""
        def decorator(func: Callable[..., T]) -> Callable[..., T]:
            @wraps(func)
            def wrapper(*args, **kwargs) -> T:
                # Simple cache key based on function name and args
                cache_key = f"{func.__name__}:{str(args)}{str(kwargs)}"
                cached = self.cache.get(cache_key.split(':')[0], {'args': str(args), 'kwargs': str(kwargs)})
                if cached is not None:
                    return cached
                result = func(*args, **kwargs)
                self.cache.set(cache_key.split(':')[0], result, {'args': str(args), 'kwargs': str(kwargs)}, ttl)
                return result
            return wrapper
        return decorator
