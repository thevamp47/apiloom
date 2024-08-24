from typing import Any, Callable, Dict, List, Optional, Union
from dataclasses import dataclass, field


@dataclass
class FieldMapping:
    """Represents a mapping between source and target fields."""
    source_field: str
    target_field: str
    type_coercion: Optional[Callable[[Any], Any]] = None
    default_value: Any = None
    required: bool = False
    transformer: Optional[Callable[[Any], Any]] = None


class FieldMapper:
    """Maps and coerces fields from source data to target structure."""
    
    def __init__(self):
        self.mappings: Dict[str, FieldMapping] = {}
    
    def add_mapping(self, mapping: FieldMapping) -> None:
        """Register a field mapping."""
        self.mappings[mapping.source_field] = mapping
    
    def add_mappings(self, mappings: List[FieldMapping]) -> None:
        """Register multiple field mappings."""
        for mapping in mappings:
            self.add_mapping(mapping)
    
    def _coerce_type(self, value: Any, target_type: Optional[Callable]) -> Any:
        """Apply type coercion to a value."""
        if value is None:
            return None
        if target_type is None:
            return value
        try:
            return target_type(value)
        except (ValueError, TypeError) as e:
            raise ValueError(f"Failed to coerce {value} to {target_type}: {e}")
    
    def _apply_transformer(self, value: Any, transformer: Optional[Callable]) -> Any:
        """Apply custom transformation function to a value."""
        if transformer is None or value is None:
            return value
        try:
            return transformer(value)
        except Exception as e:
            raise ValueError(f"Transformer failed: {e}")
    
    def map(self, source_data: Dict[str, Any], mappings: Optional[List[FieldMapping]] = None) -> Dict[str, Any]:
        """Map source data to target structure using registered or provided mappings."""
        mappings_to_use = mappings or list(self.mappings.values())
        result = {}
        
        for mapping in mappings_to_use:
            source_value = source_data.get(mapping.source_field, mapping.default_value)
            
            if source_value is None and mapping.required:
                raise ValueError(f"Required field '{mapping.source_field}' not found in source data")
            
            # Apply type coercion
            coerced_value = self._coerce_type(source_value, mapping.type_coercion)
            
            # Apply custom transformer
            transformed_value = self._apply_transformer(coerced_value, mapping.transformer)
            
            result[mapping.target_field] = transformed_value
        
        return result
    
    def map_batch(self, source_data_list: List[Dict[str, Any]], 
                  mappings: Optional[List[FieldMapping]] = None) -> List[Dict[str, Any]]:
        """Map multiple source data objects."""
        return [self.map(data, mappings) for data in source_data_list]
