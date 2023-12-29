"""APLoom - A Python library for weaving multiple API responses into unified data structures."""

__version__ = "0.1.0"
__author__ = "APLoom Contributors"
__license__ = "MIT"

from src.apiloom.schema import (
    WeavingSchema,
    APISource,
    FieldMapping,
    ConflictResolution,
)
from src.apiloom.mapper import FieldMapper, ConflictResolver

__all__ = [
    "WeavingSchema",
    "APISource",
    "FieldMapping",
    "ConflictResolution",
    "FieldMapper",
    "ConflictResolver",
]
