import pytest

from app.modules.automation.retry import retry_delay_seconds
from app.modules.automation.state_machine import WorkflowStatus, transition


def test_workflow_transition_rejects_invalid_terminal_transition() -> None:
    assert transition(WorkflowStatus.PENDING, WorkflowStatus.RUNNING) is WorkflowStatus.RUNNING
    with pytest.raises(ValueError, match="SUCCEEDED"):
        transition(WorkflowStatus.SUCCEEDED, WorkflowStatus.RUNNING)


def test_queued_work_can_cancel_but_active_work_cannot_be_force_cancelled() -> None:
    assert transition(WorkflowStatus.PENDING, WorkflowStatus.CANCELLED) is WorkflowStatus.CANCELLED
    with pytest.raises(ValueError, match="RUNNING"):
        transition(WorkflowStatus.RUNNING, WorkflowStatus.CANCELLED)


def test_retry_delay_is_exponential_and_bounded() -> None:
    assert retry_delay_seconds(1, base_seconds=2, max_seconds=20) == 2
    assert retry_delay_seconds(3, base_seconds=2, max_seconds=20) == 8
    assert retry_delay_seconds(10, base_seconds=2, max_seconds=20) == 20


@pytest.mark.parametrize("attempt", [0, -1])
def test_retry_attempt_must_be_positive(attempt: int) -> None:
    with pytest.raises(ValueError, match="positive"):
        retry_delay_seconds(attempt)
