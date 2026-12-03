
import pytest

from backend.app.agents.iteration_guard import (
    IterationGuard,
    IterationLimitExceeded,
)


def test_iteration_guard_allows_iterations():
    guard = IterationGuard(max_iterations=3)

    assert guard.can_continue() is True
    assert guard.increment() == 1
    assert guard.increment() == 2
    assert guard.increment() == 3

    assert guard.can_continue() is False


def test_iteration_guard_blocks_exceeding_limit():
    guard = IterationGuard(max_iterations=2)

    guard.increment()
    guard.increment()

    with pytest.raises(IterationLimitExceeded):
        guard.increment()


def test_iteration_guard_reset():
    guard = IterationGuard(max_iterations=2)

    guard.increment()
    guard.reset()

    assert guard.current_iteration == 0
    assert guard.can_continue() is True


def test_iteration_guard_rejects_zero_limit():
    with pytest.raises(ValueError):
        IterationGuard(max_iterations=0)
