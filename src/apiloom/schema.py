"""Schema definition and validation for API weaving."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Type, Union
from enum import Enum


class ConflictResolution(str, Enum):
    """Strategies for resolving conflicts when multiple sources have the same field."""
    FIRST = "first"
    LAST = "last"
    MERGE = "merge"
    CUSTOM = "custom"


@dataclass
class FieldMapping:
    """Defines how a source field maps to a target field."""
    source_path: str
    target_field: str
    type_coerce: Optional[Type] = None
    required: bool = False
    default: Any = None
    transform: Optional[callable] = None

    def apply_transform(self, value: Any) -> Any:
        """Apply type coercion and custom transformation to value."""
        if value is None:
            return self.default
        
        if self.type_coerce:
            try:
                value = self.type_coerce(value)
            except (ValueError, TypeError):
                if self.required:
                    raise
                return self.default
        
        if self.transform:
            value = self.transform(value)
        
        return value


@dataclass
class APISource:
    """Defines a single API source in the weaving schema."""
    name: str
    endpoint: str
    method: str = "GET"
    headers: Dict[str, str] = field(default_factory=dict)
    params: Dict[str, Any] = field(default_factory=dict)
    auth: Optional[Dict[str, str]] = None
    mappings: List[FieldMapping] = field(default_factory=list)
    timeout: int = 30
    retries: int = 3


@dataclass
class WeavingSchema:
    """Defines the complete schema for weaving multiple API sources."""
    name: str
    sources: List[APISource] = field(default_factory=list)
    conflict_resolution: ConflictResolution = ConflictResolution.FIRST
    custom_conflict_resolver: Optional[callable] = None
    cache_ttl: Optional[int] = None
    output_type: Optional[Type] = None

    def add_source(self, source: APISource) -> None:
        """Add an API source to the schema."""
        if any(s.name == source.name for s in self.sources):
            raise ValueError(f"Source with name '{source.name}' already exists")
        self.sources.append(source)

    def get_source(self, name: str) -> Optional[APISource]:
        """Retrieve a source by name."""
        return next((s for s in self.sources if s.name == name), None)

    def validate(self) -> bool:
        """Validate the schema configuration."""
        if not self.name:
            raise ValueError("Schema must have a name")
        if not self.sources:
            raise ValueError("Schema must have at least one source")
        if self.conflict_resolution == ConflictResolution.CUSTOM and not self.custom_conflict_resolver:
            raise ValueError("Custom conflict resolution requires a resolver function")
        return True
