"""Custom exceptions for apiloom library."""


class ApiloomError(Exception):
    """Base exception for all apiloom errors."""
    pass


class SchemaValidationError(ApiloomError):
    """Raised when schema validation fails."""
    pass


class MappingError(ApiloomError):
    """Raised when field mapping fails."""
    pass


class ConflictResolutionError(ApiloomError):
    """Raised when conflict resolution strategy cannot be applied."""
    pass


class TypeCoercionError(ApiloomError):
    """Raised when automatic type coercion fails."""
    pass


class CacheError(ApiloomError):
    """Raised when cache operations fail."""
    pass


class RetryExhaustedError(ApiloomError):
    """Raised when retry attempts are exhausted."""
    pass


class APIResponseError(ApiloomError):
    """Raised when API response handling encounters an error."""
    pass
