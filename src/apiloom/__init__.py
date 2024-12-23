"""Apiloom - Weave multiple API responses into unified data structures."""

from src.apiloom.schema import Schema
from src.apiloom.mapper import FieldMapper
from src.apiloom.conflict_resolver import ConflictResolver
from src.apiloom.response_handler import ResponseHandler
from src.apiloom.cache import ResponseCache, CacheEntry

__version__ = "0.5.0"
__all__ = [
    "Schema",
    "FieldMapper",
    "ConflictResolver",
    "ResponseHandler",
    "ResponseCache",
    "CacheEntry",
]
