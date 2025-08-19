import time
import logging
from typing import Callable, TypeVar, Any, Optional
from enum import Enum

logger = logging.getLogger(__name__)

T = TypeVar('T')


class BackoffStrategy(Enum):
    """Enumeration of available backoff strategies."""
    EXPONENTIAL = "exponential"
    LINEAR = "linear"
    FIXED = "fixed"


class RetryConfig:
    """Configuration for retry behavior."""

    def __init__(
        self,
        max_attempts: int = 3,
        initial_delay: float = 1.0,
        max_delay: float = 60.0,
        backoff_strategy: BackoffStrategy = BackoffStrategy.EXPONENTIAL,
        backoff_factor: float = 2.0,
        jitter: bool = True,
    ):
        """Initialize retry configuration.

        Args:
            max_attempts: Maximum number of retry attempts
            initial_delay: Initial delay in seconds
            max_delay: Maximum delay in seconds
            backoff_strategy: Strategy for calculating delay
            backoff_factor: Multiplier for exponential/linear backoff
            jitter: Whether to add randomness to delays
        """
        self.max_attempts = max_attempts
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.backoff_strategy = backoff_strategy
        self.backoff_factor = backoff_factor
        self.jitter = jitter

    def calculate_delay(self, attempt: int) -> float:
        """Calculate delay for given attempt number.

        Args:
            attempt: Zero-indexed attempt number

        Returns:
            Delay in seconds
        """
        if self.backoff_strategy == BackoffStrategy.EXPONENTIAL:
            delay = self.initial_delay * (self.backoff_factor ** attempt)
        elif self.backoff_strategy == BackoffStrategy.LINEAR:
            delay = self.initial_delay * (1 + self.backoff_factor * attempt)
        else:  # FIXED
            delay = self.initial_delay

        delay = min(delay, self.max_delay)

        if self.jitter:
            import random
            delay *= random.uniform(0.8, 1.2)

        return delay


class RetryableError(Exception):
    """Exception indicating operation should be retried."""
    pass


def with_retry(
    func: Callable[..., T],
    config: Optional[RetryConfig] = None,
    retriable_exceptions: tuple = (RetryableError, TimeoutError),
) -> Callable[..., T]:
    """Decorator to add retry logic to a function.

    Args:
        func: Function to wrap
        config: Retry configuration
        retriable_exceptions: Tuple of exceptions that trigger retry

    Returns:
        Wrapped function with retry logic
    """
    if config is None:
        config = RetryConfig()

    def wrapper(*args: Any, **kwargs: Any) -> T:
        for attempt in range(config.max_attempts):
            try:
                return func(*args, **kwargs)
            except retriable_exceptions as e:
                if attempt == config.max_attempts - 1:
                    logger.error(f"Max retries exceeded for {func.__name__}")
                    raise

                delay = config.calculate_delay(attempt)
                logger.warning(
                    f"Attempt {attempt + 1}/{config.max_attempts} failed for "
                    f"{func.__name__}: {str(e)}. Retrying in {delay:.2f}s"
                )
                time.sleep(delay)

        return func(*args, **kwargs)

    return wrapper


async def async_with_retry(
    coro: Callable[..., T],
    config: Optional[RetryConfig] = None,
    retriable_exceptions: tuple = (RetryableError, TimeoutError),
) -> Callable[..., T]:
    """Decorator to add async retry logic to a coroutine.

    Args:
        coro: Coroutine function to wrap
        config: Retry configuration
        retriable_exceptions: Tuple of exceptions that trigger retry

    Returns:
        Wrapped coroutine with retry logic
    """
    import asyncio

    if config is None:
        config = RetryConfig()

    async def wrapper(*args: Any, **kwargs: Any) -> T:
        for attempt in range(config.max_attempts):
            try:
                return await coro(*args, **kwargs)
            except retriable_exceptions as e:
                if attempt == config.max_attempts - 1:
                    logger.error(f"Max retries exceeded for {coro.__name__}")
                    raise

                delay = config.calculate_delay(attempt)
                logger.warning(
                    f"Attempt {attempt + 1}/{config.max_attempts} failed for "
                    f"{coro.__name__}: {str(e)}. Retrying in {delay:.2f}s"
                )
                await asyncio.sleep(delay)

        return await coro(*args, **kwargs)

    return wrapper
