"""Conflict resolution strategies for handling duplicate fields from multiple API sources."""

from enum import Enum
from typing import Any, List, Callable, Optional
from abc import ABC, abstractmethod


class ResolutionStrategy(str, Enum):
    """Enum of available conflict resolution strategies."""
    
    FIRST_WIN = "first_win"
    LAST_WIN = "last_win"
    MERGE = "merge"
    CUSTOM = "custom"


class ConflictResolver(ABC):
    """Base class for conflict resolution strategies."""
    
    @abstractmethod
    def resolve(self, values: List[Any], field_name: str) -> Any:
        """Resolve conflicts between multiple values.
        
        Args:
            values: List of conflicting values from different sources
            field_name: Name of the field being resolved
            
        Returns:
            The resolved value
        """
        pass


class FirstWinResolver(ConflictResolver):
    """Returns the first non-None value."""
    
    def resolve(self, values: List[Any], field_name: str) -> Any:
        """Return the first non-None value."""
        for value in values:
            if value is not None:
                return value
        return None


class LastWinResolver(ConflictResolver):
    """Returns the last non-None value."""
    
    def resolve(self, values: List[Any], field_name: str) -> Any:
        """Return the last non-None value."""
        for value in reversed(values):
            if value is not None:
                return value
        return None


class MergeResolver(ConflictResolver):
    """Merges values based on their type."""
    
    def resolve(self, values: List[Any], field_name: str) -> Any:
        """Merge values intelligently based on type."""
        non_none_values = [v for v in values if v is not None]
        
        if not non_none_values:
            return None
        
        if len(non_none_values) == 1:
            return non_none_values[0]
        
        # For lists, concatenate
        if all(isinstance(v, list) for v in non_none_values):
            result = []
            for lst in non_none_values:
                result.extend(lst)
            return result
        
        # For dicts, merge recursively
        if all(isinstance(v, dict) for v in non_none_values):
            result = {}
            for d in non_none_values:
                result.update(d)
            return result
        
        # For primitives, return last value
        return non_none_values[-1]


class CustomResolver(ConflictResolver):
    """Uses a custom function to resolve conflicts."""
    
    def __init__(self, func: Callable[[List[Any], str], Any]):
        """Initialize with custom resolution function.
        
        Args:
            func: Function that takes (values, field_name) and returns resolved value
        """
        self.func = func
    
    def resolve(self, values: List[Any], field_name: str) -> Any:
        """Use custom function to resolve conflicts."""
        return self.func(values, field_name)


class ConflictResolverFactory:
    """Factory for creating conflict resolvers."""
    
    _resolvers = {
        ResolutionStrategy.FIRST_WIN: FirstWinResolver,
        ResolutionStrategy.LAST_WIN: LastWinResolver,
        ResolutionStrategy.MERGE: MergeResolver,
    }
    
    @classmethod
    def create(cls, strategy: ResolutionStrategy, 
               custom_func: Optional[Callable] = None) -> ConflictResolver:
        """Create a conflict resolver based on strategy.
        
        Args:
            strategy: The resolution strategy to use
            custom_func: Custom function for CUSTOM strategy
            
        Returns:
            A ConflictResolver instance
        """
        if strategy == ResolutionStrategy.CUSTOM:
            if custom_func is None:
                raise ValueError("custom_func required for CUSTOM strategy")
            return CustomResolver(custom_func)
        
        if strategy not in cls._resolvers:
            raise ValueError(f"Unknown strategy: {strategy}")
        
        return cls._resolvers[strategy]()
