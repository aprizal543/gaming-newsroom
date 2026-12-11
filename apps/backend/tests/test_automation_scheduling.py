from datetime import UTC, datetime, timedelta

import pytest

from app.modules.automation.scheduling import coalesced_occurrence


def test_coalesces_missed_fixed_intervals_into_one_due_occurrence() -> None:
    start = datetime(2026, 12, 11, 0, 0, tzinfo=UTC)
    due = start + timedelta(seconds=10)
    now = start + timedelta(seconds=100)

    occurrence, next_due = coalesced_occurrence(due, 10, now)

    assert occurrence == due
    assert next_due > now
    assert next_due == start + timedelta(seconds=110)


@pytest.mark.parametrize("interval", [0, -1, 86401])
def test_rejects_out_of_bounds_interval(interval: int) -> None:
    with pytest.raises(ValueError):
        coalesced_occurrence(datetime.now(UTC), interval, datetime.now(UTC))
