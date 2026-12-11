def retry_delay_seconds(
    attempt: int,
    *,
    base_seconds: float = 2.0,
    max_seconds: float = 300.0,
) -> float:
    if attempt < 1:
        raise ValueError("attempt must be positive")
    if base_seconds <= 0 or max_seconds <= 0:
        raise ValueError("retry delay bounds must be positive")
    return min(base_seconds * (2 ** (attempt - 1)), max_seconds)
