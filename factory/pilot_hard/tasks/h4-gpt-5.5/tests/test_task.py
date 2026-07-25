import pytest

from solution import WorkflowQueue


def test_empty_queue_and_limit_zero():
    q = WorkflowQueue()
    assert q.status("missing") == "unknown"
    assert q.peek_ready(0) == []
    assert q.pop_ready(0) == []
    q.add("a")
    assert q.peek_ready(0, limit=0) == []
    assert q.status("a") == "pending"


def test_ready_order_uses_priority_time_then_insertion():
    q = WorkflowQueue()
    q.add("slow_high", priority=10, available_at=5)
    q.add("early_low", priority=1, available_at=0)
    q.add("early_high", priority=10, available_at=0)
    q.add("same_as_early_high", priority=10, available_at=0)

    assert q.peek_ready(0) == ["early_high", "same_as_early_high", "early_low"]
    assert q.peek_ready(5) == [
        "early_high",
        "same_as_early_high",
        "slow_high",
        "early_low",
    ]

    assert q.pop_ready(5, limit=2) == ["early_high", "same_as_early_high"]
    assert q.status("early_high") == "running"
    assert q.status("same_as_early_high") == "running"
    assert q.peek_ready(5) == ["slow_high", "early_low"]


def test_pop_changes_state_and_complete_unlocks_dependents():
    q = WorkflowQueue()
    q.add("compile")
    q.add("unit", depends_on=["compile"])
    q.add("integration", depends_on=["unit"])

    assert q.peek_ready(0) == ["compile"]
    assert q.pop_ready(0) == ["compile"]
    assert q.peek_ready(0) == []

    q.complete("compile")
    assert q.status("compile") == "completed"
    assert q.peek_ready(0) == ["unit"]

    assert q.pop_ready(0) == ["unit"]
    q.complete("unit")
    assert q.peek_ready(0) == ["integration"]


def test_unknown_dependency_blocks_until_added_and_completed():
    q = WorkflowQueue()
    q.add("deploy", depends_on=["package"])
    assert q.peek_ready(100) == []

    q.add("package", priority=5)
    assert q.peek_ready(100) == ["package"]

    assert q.pop_ready(100) == ["package"]
    q.complete("package")
    assert q.peek_ready(100) == ["deploy"]


def test_reschedule_preserves_original_insertion_tie_breaker():
    q = WorkflowQueue()
    q.add("a", priority=0)
    q.add("b", priority=1)
    q.add("c", priority=1)

    q.reschedule("a", priority=1)

    assert q.peek_ready(0) == ["a", "b", "c"]
    assert q.pop_ready(0, limit=1) == ["a"]
    assert q.peek_ready(0) == ["b", "c"]


def test_reschedule_changes_readiness_and_priority_without_state_change():
    q = WorkflowQueue()
    q.add("a", priority=5, available_at=10)
    q.add("b", priority=1, available_at=0)

    assert q.peek_ready(0) == ["b"]
    q.reschedule("a", priority=0, available_at=0)
    assert q.status("a") == "pending"
    assert q.peek_ready(0) == ["b", "a"]

    assert q.pop_ready(0, limit=1) == ["b"]
    q.reschedule("a", priority=3)
    assert q.peek_ready(0) == ["a"]


def test_pop_limit_marks_only_returned_tasks_running():
    q = WorkflowQueue()
    q.add("a", priority=1)
    q.add("b", priority=3)
    q.add("c", priority=2)

    assert q.pop_ready(0, limit=2) == ["b", "c"]
    assert q.status("b") == "running"
    assert q.status("c") == "running"
    assert q.status("a") == "pending"
    assert q.peek_ready(0) == ["a"]


def test_cancel_cascades_through_pending_dependents_in_insertion_order():
    q = WorkflowQueue()
    q.add("root")
    q.add("child1", depends_on=["root"])
    q.add("grandchild", depends_on=["child1"])
    q.add("child2", depends_on=["root"])
    q.add("independent")

    assert q.cancel("root") == ["root", "child1", "grandchild", "child2"]
    assert q.status("root") == "canceled"
    assert q.status("child1") == "canceled"
    assert q.status("grandchild") == "canceled"
    assert q.status("child2") == "canceled"
    assert q.peek_ready(0) == ["independent"]


def test_cancel_running_task_cascades_to_dependents():
    q = WorkflowQueue()
    q.add("provider")
    q.add("consumer", depends_on=["provider"])
    q.add("other")

    assert q.pop_ready(0, limit=1) == ["provider"]
    assert q.cancel("provider") == ["provider", "consumer"]
    assert q.status("provider") == "canceled"
    assert q.status("consumer") == "canceled"
    assert q.peek_ready(0) == ["other"]


def test_cancel_late_added_dependency_returns_root_first():
    q = WorkflowQueue()
    q.add("late_user", depends_on=["provider"])
    q.add("provider")

    assert q.cancel("provider") == ["provider", "late_user"]
    assert q.status("provider") == "canceled"
    assert q.status("late_user") == "canceled"


def test_duplicate_dependencies_and_completed_dependencies():
    q = WorkflowQueue()
    q.add("base")
    assert q.pop_ready(0) == ["base"]
    q.complete("base")

    q.add("child", depends_on=["base", "base"])
    assert q.peek_ready(0) == ["child"]


def test_cycle_rejection_leaves_queue_usable():
    q = WorkflowQueue()
    q.add("a", depends_on=["b"])

    with pytest.raises(ValueError):
        q.add("b", depends_on=["a"])

    assert q.status("b") == "unknown"
    q.add("b")
    assert q.peek_ready(0) == ["b"]
    assert q.pop_ready(0) == ["b"]
    q.complete("b")
    assert q.peek_ready(0) == ["a"]

    with pytest.raises(ValueError):
        q.add("self", depends_on=["self"])


def test_error_paths_for_unknown_duplicate_and_wrong_state_operations():
    q = WorkflowQueue()
    q.add("a")

    with pytest.raises(ValueError):
        q.add("a")
    with pytest.raises(KeyError):
        q.complete("missing")
    with pytest.raises(KeyError):
        q.reschedule("missing", priority=2)
    with pytest.raises(KeyError):
        q.cancel("missing")
    with pytest.raises(ValueError):
        q.complete("a")

    assert q.pop_ready(0) == ["a"]

    with pytest.raises(ValueError):
        q.reschedule("a", priority=2)

    q.complete("a")

    with pytest.raises(ValueError):
        q.cancel("a")
    with pytest.raises(ValueError):
        q.complete("a")


def test_validation_for_times_limits_and_canceled_dependencies():
    q = WorkflowQueue()

    with pytest.raises(TypeError):
        q.add("bad_priority", priority=1.5)
    with pytest.raises(TypeError):
        q.add("bad_time", available_at="0")

    q.add("a")
    assert q.cancel("a") == ["a"]

    with pytest.raises(ValueError):
        q.add("b", depends_on=["a"])

    q.add("c")
    with pytest.raises(TypeError):
        q.peek_ready("0")
    with pytest.raises(ValueError):
        q.peek_ready(0, limit=-1)
    with pytest.raises(TypeError):
        q.pop_ready(0, limit=1.2)
