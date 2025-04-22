"""Field mapping and type coercion module for API responses."""

import json
from typing import Any, Dict, List, Optional, Union, Type
from datetime import datetime
from decimal import Decimal, InvalidOperation


class TypeCoercionError(Exception):
    """Raised when type coercion fails."""
    pass


class FieldMapper:
    """Maps and coerces API response fields to target types."""

    # Type mapping for string representations
    TYPE_COERCERS = {
        'string': str,
        'integer': int,
        'float': float,
        'boolean': bool,
        'decimal': Decimal,
    }

    @staticmethod
    def coerce_value(value: Any, target_type: str) -> Any:
        """Coerce a value to the target type with proper error handling.
        
        Args:
            value: The value to coerce
            target_type: The target type name (e.g., 'string', 'integer')
            
        Returns:
            The coerced value
            
        Raises:
            TypeCoercionError: If coercion fails
        """
        if value is None:
            return None

        try:
            if target_type == 'string':
                if isinstance(value, bool):
                    return 'true' if value else 'false'
                if isinstance(value, (dict, list)):
                    return json.dumps(value)
                return str(value)

            elif target_type == 'integer':
                if isinstance(value, bool):
                    raise TypeCoercionError(
                        f"Cannot coerce boolean {value} to integer"
                    )
                if isinstance(value, str):
                    value = value.strip()
                    if not value:
                        raise TypeCoercionError("Empty string cannot be coerced to integer")
                return int(float(value))  # Handle "1.5" -> 1

            elif target_type == 'float':
                if isinstance(value, bool):
                    raise TypeCoercionError(
                        f"Cannot coerce boolean {value} to float"
                    )
                if isinstance(value, str):
                    value = value.strip()
                    if not value:
                        raise TypeCoercionError("Empty string cannot be coerced to float")
                return float(value)

            elif target_type == 'boolean':
                if isinstance(value, bool):
                    return value
                if isinstance(value, str):
                    lower_val = value.lower().strip()
                    if lower_val in ('true', '1', 'yes', 'on'):
                        return True
                    elif lower_val in ('false', '0', 'no', 'off', ''):
                        return False
                    else:
                        raise TypeCoercionError(
                            f"String '{value}' cannot be coerced to boolean"
                        )
                return bool(value)

            elif target_type == 'decimal':
                if isinstance(value, bool):
                    raise TypeCoercionError(
                        f"Cannot coerce boolean {value} to decimal"
                    )
                if isinstance(value, str):
                    value = value.strip()
                    if not value:
                        raise TypeCoercionError("Empty string cannot be coerced to decimal")
                return Decimal(str(value))

            else:
                return value

        except (ValueError, TypeError, InvalidOperation) as e:
            raise TypeCoercionError(
                f"Failed to coerce {repr(value)} to {target_type}: {str(e)}"
            )

    def map_fields(self, response: Dict[str, Any], schema: Dict[str, Any]) -> Dict[str, Any]:
        """Map response fields according to schema.
        
        Args:
            response: The API response dictionary
            schema: The field schema with type information
            
        Returns:
            Mapped dictionary with coerced types
            
        Raises:
            TypeCoercionError: If field coercion fails
        """
        mapped = {}

        for field_name, field_spec in schema.items():
            if isinstance(field_spec, dict):
                source_field = field_spec.get('source', field_name)
                target_type = field_spec.get('type', 'string')
                required = field_spec.get('required', False)
            else:
                source_field = field_name
                target_type = field_spec
                required = False

            if source_field in response:
                value = response[source_field]
                try:
                    mapped[field_name] = self.coerce_value(value, target_type)
                except TypeCoercionError:
                    if required:
                        raise
                    mapped[field_name] = None
            elif required:
                raise TypeCoercionError(f"Required field '{source_field}' not found in response")

        return mapped

    def validate_schema(self, schema: Dict[str, Any]) -> bool:
        """Validate that schema contains valid type specifications.
        
        Args:
            schema: The schema to validate
            
        Returns:
            True if schema is valid
            
        Raises:
            ValueError: If schema contains invalid types
        """
        valid_types = set(self.TYPE_COERCERS.keys()) | {'object', 'array'}

        for field_name, field_spec in schema.items():
            if isinstance(field_spec, str):
                if field_spec not in valid_types:
                    raise ValueError(f"Invalid type '{field_spec}' for field '{field_name}'")
            elif isinstance(field_spec, dict):
                field_type = field_spec.get('type', 'string')
                if field_type not in valid_types:
                    raise ValueError(f"Invalid type '{field_type}' for field '{field_name}'")

        return True
