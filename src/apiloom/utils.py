"""Utility functions for apiloom library."""

from typing import Any, Dict, Type, Union
from src.apiloom.exceptions import TypeCoercionError


def coerce_type(value: Any, target_type: Type) -> Any:
    """Coerce a value to the target type.
    
    Args:
        value: The value to coerce.
        target_type: The target type to coerce to.
        
    Returns:
        The coerced value.
        
    Raises:
        TypeCoercionError: If coercion fails.
    """
    if value is None:
        return None
    
    if isinstance(value, target_type):
        return value
    
    try:
        if target_type is bool:
            if isinstance(value, str):
                return value.lower() in ('true', '1', 'yes', 'on')
            return bool(value)
        elif target_type is int:
            return int(value)
        elif target_type is float:
            return float(value)
        elif target_type is str:
            return str(value)
        elif target_type is dict:
            if isinstance(value, dict):
                return value
            raise TypeCoercionError(f"Cannot coerce {type(value)} to dict")
        elif target_type is list:
            if isinstance(value, list):
                return value
            return [value]
        else:
            return target_type(value)
    except (ValueError, TypeError) as e:
        raise TypeCoercionError(
            f"Failed to coerce {value!r} to {target_type.__name__}: {str(e)}"
        )


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Recursively merge override dictionary into base dictionary.
    
    Args:
        base: The base dictionary.
        override: The dictionary to merge into base.
        
    Returns:
        A new merged dictionary.
    """
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def flatten_dict(data: Dict[str, Any], parent_key: str = "", separator: str = ".") -> Dict[str, Any]:
    """Flatten nested dictionary structure.
    
    Args:
        data: The dictionary to flatten.
        parent_key: The parent key for nested items.
        separator: The separator to use in flattened keys.
        
    Returns:
        A flattened dictionary.
    """
    items = []
    for key, value in data.items():
        new_key = f"{parent_key}{separator}{key}" if parent_key else key
        if isinstance(value, dict):
            items.extend(flatten_dict(value, new_key, separator).items())
        else:
            items.append((new_key, value))
    return dict(items)
