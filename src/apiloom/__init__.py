"""APILoom: Weave multiple API responses into unified data structures."""

__version__ = "0.1.0"

from .schema import APISchema
from .mapper import FieldMapper
from .conflict_resolver import (
    ConflictResolver,
    ResolutionStrategy,
    ConflictResolverFactory,
    FirstWinResolver,
    LastWinResolver,
    MergeResolver,
    CustomResolver,
)

__all__ = [
    "APISchema",
    "FieldMapper",
    "ConflictResolver",
    "ResolutionStrategy",
    "ConflictResolverFactory",
    "FirstWinResolver",
    "LastWinResolver",
    "MergeResolver",
    "CustomResolver",
]
