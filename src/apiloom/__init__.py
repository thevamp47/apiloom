"""
apiloom - Weave multiple API responses into unified data structures.

A Python library for aggregating data from multiple REST APIs with declarative
schema mapping, automatic type conversion, and intelligent field merging.
"""

__version__ = '0.1.0'
__author__ = 'Your Name'
__license__ = 'MIT'

from apiloom.core import Loom
from apiloom.schema import Schema
from apiloom.exceptions import (
    ApiloomError,
    SchemaError,
    MappingError,
    CacheError,
)

__all__ = [
    'Loom',
    'Schema',
    'ApiloomError',
    'SchemaError',
    'MappingError',
    'CacheError',
]
