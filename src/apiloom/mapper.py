"""Field mapping and data transformation utilities."""

from typing import Any, Dict, List, Optional, Tuple
from src.apiloom.schema import FieldMapping, APISource, ConflictResolution


class FieldMapper:
    """Handles extraction and transformation of fields from API responses."""

    @staticmethod
    def extract_field(data: Dict[str, Any], path: str) -> Optional[Any]:
        """Extract a field from nested dictionary using dot notation.
        
        Args:
            data: Source data dictionary
            path: Field path using dot notation (e.g., 'user.profile.name')
            
        Returns:
            The extracted value or None if path doesn't exist
        """
        keys = path.split(".")
        current = data
        
        for key in keys:
            if isinstance(current, dict):
                current = current.get(key)
                if current is None:
                    return None
            else:
                return None
        
        return current

    @staticmethod
    def apply_mapping(data: Dict[str, Any], mapping: FieldMapping) -> Tuple[str, Any]:
        """Apply a field mapping to extract and transform a value.
        
        Args:
            data: Source data dictionary
            mapping: Field mapping configuration
            
        Returns:
            Tuple of (target_field, transformed_value)
        """
        value = FieldMapper.extract_field(data, mapping.source_path)
        transformed = mapping.apply_transform(value)
        return (mapping.target_field, transformed)

    @staticmethod
    def apply_mappings(data: Dict[str, Any], mappings: List[FieldMapping]) -> Dict[str, Any]:
        """Apply multiple field mappings to extract and transform values.
        
        Args:
            data: Source data dictionary
            mappings: List of field mappings
            
        Returns:
            Dictionary of mapped fields
        """
        result = {}
        for mapping in mappings:
            field_name, value = FieldMapper.apply_mapping(data, mapping)
            result[field_name] = value
        return result


class ConflictResolver:
    """Resolves conflicts when multiple sources provide the same field."""

    @staticmethod
    def resolve(values: Dict[str, Any], strategy: ConflictResolution,
                custom_resolver: Optional[callable] = None) -> Dict[str, Any]:
        """Resolve conflicting field values based on strategy.
        
        Args:
            values: Dictionary mapping source names to field values
            strategy: Conflict resolution strategy
            custom_resolver: Custom resolver function for CUSTOM strategy
            
        Returns:
            Dictionary with resolved values
        """
        if not values:
            return {}
        
        if strategy == ConflictResolution.FIRST:
            return ConflictResolver._resolve_first(values)
        elif strategy == ConflictResolution.LAST:
            return ConflictResolver._resolve_last(values)
        elif strategy == ConflictResolution.MERGE:
            return ConflictResolver._resolve_merge(values)
        elif strategy == ConflictResolution.CUSTOM:
            if not custom_resolver:
                raise ValueError("Custom resolver function is required")
            return custom_resolver(values)
        else:
            return ConflictResolver._resolve_first(values)

    @staticmethod
    def _resolve_first(values: Dict[str, Any]) -> Dict[str, Any]:
        """Use the first non-None value."""
        for value in values.values():
            if value is not None:
                return {"value": value}
        return {"value": None}

    @staticmethod
    def _resolve_last(values: Dict[str, Any]) -> Dict[str, Any]:
        """Use the last non-None value."""
        last_value = None
        for value in values.values():
            if value is not None:
                last_value = value
        return {"value": last_value}

    @staticmethod
    def _resolve_merge(values: Dict[str, Any]) -> Dict[str, Any]:
        """Merge all values (concatenate lists, merge dicts)."""
        merged = None
        for value in values.values():
            if value is None:
                continue
            if merged is None:
                merged = value
            elif isinstance(merged, list) and isinstance(value, list):
                merged.extend(value)
            elif isinstance(merged, dict) and isinstance(value, dict):
                merged.update(value)
        return {"value": merged}
