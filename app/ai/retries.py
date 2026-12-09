import logging
import time
from collections.abc import Callable
from typing import TypeVar

from anthropic import APIConnectionError

logger = logging.getLogger(__name__)

T = TypeVar("T")


def run_with_connection_retries(operation: Callable[[], T], name: str) -> T:
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        try:
            return operation()
        except APIConnectionError:
            if attempt == max_attempts:
                raise
            delay = 2 ** (attempt - 1)
            logger.warning(
                "Anthropic %s request failed to connect (attempt %d/%d); retrying in %d seconds",
                name,
                attempt,
                max_attempts,
                delay,
            )
            time.sleep(delay)

    raise RuntimeError("Unreachable retry state")
