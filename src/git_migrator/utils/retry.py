import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def retry(operation: Callable[[], T], attempts: int, delay_seconds: float) -> T:
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            return operation()
        except Exception as exc:
            last_error = exc
            if attempt < attempts and delay_seconds > 0:
                time.sleep(delay_seconds)
    if last_error is None:
        raise RuntimeError("retry operation failed without an exception")
    raise last_error

