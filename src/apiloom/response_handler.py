"""Response handling and transformation module."""

from typing import Any, Dict, List, Optional
from .mapper import FieldMapper, TypeCoercionError
from .cache import ResponseCache


class ResponseHandler:
    """Handles API response processing with mapping and caching."""

    def __init__(self, cache_enabled: bool = True):
        """Initialize response handler.
        
        Args:
            cache_enabled: Whether to enable response caching
        """
        self.mapper = FieldMapper()
        self.cache = ResponseCache() if cache_enabled else None

    def process_response(
        self,
        response: Dict[str, Any],
        schema: Dict[str, Any],
        cache_key: Optional[str] = None
    ) -> Dict[str, Any]:
        """Process an API response with schema mapping.
        
        Args:
            response: The raw API response
            schema: The field schema for mapping
            cache_key: Optional cache key for storing result
            
        Returns:
            Processed and mapped response
            
        Raises:
            TypeCoercionError: If response cannot be mapped to schema
            ValueError: If schema is invalid
        """
        if cache_key and self.cache:
            cached = self.cache.get(cache_key)
            if cached is not None:
                return cached

        # Validate schema before processing
        try:
            self.mapper.validate_schema(schema)
        except ValueError as e:
            raise ValueError(f"Invalid schema: {str(e)}")

        # Map fields with type coercion
        try:
            mapped = self.mapper.map_fields(response, schema)
        except TypeCoercionError as e:
            raise TypeCoercionError(f"Failed to process response: {str(e)}")

        # Cache the result
        if cache_key and self.cache:
            self.cache.set(cache_key, mapped)

        return mapped

    def process_batch(
        self,
        responses: List[Dict[str, Any]],
        schema: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Process multiple API responses.
        
        Args:
            responses: List of API responses
            schema: The field schema for mapping
            
        Returns:
            List of processed responses
            
        Raises:
            TypeCoercionError: If any response cannot be mapped
        """
        results = []
        errors = []

        for idx, response in enumerate(responses):
            try:
                processed = self.mapper.map_fields(response, schema)
                results.append(processed)
            except TypeCoercionError as e:
                errors.append({
                    'index': idx,
                    'error': str(e),
                    'response': response
                })

        if errors:
            raise TypeCoercionError(
                f"Failed to process {len(errors)} response(s): {errors[0]['error']}"
            )

        return results

    def clear_cache(self) -> None:
        """Clear the response cache."""
        if self.cache:
            self.cache.clear()
