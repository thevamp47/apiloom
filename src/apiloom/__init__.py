"""Apiloom: Weave multiple API responses into unified data structures.

A Python library for combining multiple API responses with automatic field mapping,
conflict resolution, caching, and retry logic.
"""

from src.apiloom.schema import Schema
from src.apiloom.mapper import FieldMapper
from src.apiloom.conflict_resolver import ConflictResolver
from src.apiloom.cache import ResponseCache
from src.apiloom.retry import RetryManager
from src.apiloom.response_handler import ResponseHandler
from src.apiloom.exceptions import (
    ApiloomError,
    SchemaValidationError,
    MappingError,
    ConflictResolutionError,
    TypeCoercionError,
    CacheError,
    RetryExhaustedError,
    APIResponseError,
)

__version__ = "0.1.0"
__author__ = "Apiloom Contributors"

__all__ = [
    "Schema",
    "FieldMapper",
    "ConflictResolver",
    "ResponseCache",
    "RetryManager",
    "ResponseHandler",
    "ApiloomError",
    "SchemaValidationError",
    "MappingError",
    "ConflictResolutionError",
    "TypeCoercionError",
    "CacheError",
    "RetryExhaustedError",
    "APIResponseError",
]
