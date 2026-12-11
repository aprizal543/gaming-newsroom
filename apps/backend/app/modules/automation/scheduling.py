from datetime import datetime, timedelta

MAX_INTERVAL_SECONDS = 86_400


def coalesced_occurrence(
    next_due: datetime, interval_seconds: int, database_now: datetime
) -> tuple[datetime, datetime]:
    """Return one oldest due occurrence and advance to the first future slot."""
    if not 1 <= interval_seconds <= MAX_INTERVAL_SECONDS:
        raise ValueError("interval must be between 1 and 86400 seconds")
    if next_due.tzinfo is None or database_now.tzinfo is None:
        raise ValueError("schedule timestamps must be timezone-aware")
    if next_due > database_now:
        raise ValueError("schedule is not due")
    interval = timedelta(seconds=interval_seconds)
    elapsed = database_now - next_due
    skipped = int(elapsed.total_seconds() // interval_seconds)
    return next_due, next_due + interval * (skipped + 1)
