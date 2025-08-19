"""APiLoom: Weave multiple API responses into unified data structures."""

from src.apiloom.schema import Schema
from src.apiloom.mapper import Mapper
from src.apiloom.conflict_resolver import ConflictResolver
from src.apiloom.response_handler import ResponseHandler
from src.apiloom.cache import Cache
from src.apiloom.retry import (
    RetryConfig,
    BackoffStrategy,
    RetryableError,
    with_retry,
    async_with_retry,
)

__version__ = "0.1.0"

__all__ = [
    "Schema",
    "Mapper",
    "ConflictResolver",
    "ResponseHandler",
    "Cache",
    "RetryConfig",
    "BackoffStrategy",
    "RetryableError",
    "with_retry",
    "async_with_retry",
]
