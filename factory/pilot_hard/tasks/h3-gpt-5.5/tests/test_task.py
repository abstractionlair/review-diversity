import pytest

from solution import TaskScheduler


def test_empty_scheduler_queries_are_harmless():
    scheduler = TaskScheduler()

    assert len(scheduler) == 0
    assert scheduler.peek_ready(100) == []
    assert scheduler.pop_ready(100) == []
    assert scheduler.get("missing") is None
    assert scheduler.cancel("missing") is False
    assert scheduler.postpone("missing", 5) is False
    assert len(scheduler) == 0


def test_schedule_get_and_update_replace_data_without_adding_task():
    scheduler = TaskScheduler()

    scheduler.schedule("alpha", 1, 10, "old")
    scheduler.schedule("alpha", 3, 5, {"version": 2})

    assert len(scheduler) == 1
    assert scheduler.get("alpha") == (3, 5, {"version": 2})
    assert scheduler.peek_ready(4) == []
    assert scheduler.pop_ready(5) == [("alpha", {"version": 2})]
    assert len(scheduler) == 0


def test_pop_ready_filters_by_due_time_and_removes_only_returned_tasks():
    scheduler = TaskScheduler()

    scheduler.schedule("early", 1, 3, "E")
    scheduler.schedule("late", 9, 10, "L")
    scheduler.schedule("also_early", 2, 5, "AE")

    assert scheduler.pop_ready(5) == [("also_early", "AE"), ("early", "E")]
    assert len(scheduler) == 1
    assert scheduler.get("late") == (9, 10, "L")
    assert scheduler.pop_ready(10) == [("late", "L")]
    assert len(scheduler) == 0


def test_ready_order_uses_priority_then_due_then_insertion_order():
    scheduler = TaskScheduler()

    scheduler.schedule("low", 1, 5, "low")
    scheduler.schedule("high_late", 3, 10, "high_late")
    scheduler.schedule("high_early_a", 3, 4, "high_early_a")
    scheduler.schedule("high_early_b", 3, 4, "high_early_b")

    assert scheduler.peek_ready(10) == [
        ("high_early_a", "high_early_a"),
        ("high_early_b", "high_early_b"),
        ("high_late", "high_late"),
        ("low", "low"),
    ]


def test_peek_limit_does_not_remove_but_pop_limit_does():
    scheduler = TaskScheduler()

    scheduler.schedule("a", 5, 1, "A")
    scheduler.schedule("b", 5, 1, "B")
    scheduler.schedule("c", 5, 1, "C")

    assert scheduler.peek_ready(1, limit=2) == [("a", "A"), ("b", "B")]
    assert len(scheduler) == 3

    assert scheduler.pop_ready(1, limit=2) == [("a", "A"), ("b", "B")]
    assert len(scheduler) == 1
    assert scheduler.pop_ready(1) == [("c", "C")]
    assert len(scheduler) == 0


def test_cancel_removes_task_and_rescheduling_same_id_gets_fresh_order():
    scheduler = TaskScheduler()

    scheduler.schedule("a", 4, 1, "first-a")
    scheduler.schedule("b", 4, 1, "b")
    assert scheduler.cancel("a") is True

    scheduler.schedule("a", 4, 1, "second-a")

    assert len(scheduler) == 2
    assert scheduler.pop_ready(1) == [("b", "b"), ("a", "second-a")]
    assert scheduler.cancel("a") is False


def test_postpone_changes_due_without_changing_priority_or_tie_order():
    scheduler = TaskScheduler()

    scheduler.schedule("a", 10, 5, "A")
    scheduler.schedule("b", 10, 6, "B")

    assert scheduler.postpone("a", 3) is True
    assert scheduler.get("a") == (10, 8, "A")
    assert scheduler.peek_ready(6) == [("b", "B")]
    assert scheduler.pop_ready(10) == [("b", "B"), ("a", "A")]


def test_updating_existing_task_preserves_original_insertion_order_for_ties():
    scheduler = TaskScheduler()

    scheduler.schedule("a", 1, 10, "A1")
    scheduler.schedule("b", 1, 10, "B")
    scheduler.schedule("a", 1, 10, "A2")

    assert len(scheduler) == 2
    assert scheduler.pop_ready(10) == [("a", "A2"), ("b", "B")]


def test_update_interacts_with_readiness_priority_and_removal():
    scheduler = TaskScheduler()

    scheduler.schedule("x", 1, 10, "old-x")
    scheduler.schedule("y", 5, 5, "y")
    scheduler.schedule("x", 9, 3, "new-x")

    assert scheduler.peek_ready(4) == [("x", "new-x")]
    assert len(scheduler) == 2

    assert scheduler.pop_ready(5) == [("x", "new-x"), ("y", "y")]
    assert len(scheduler) == 0
    assert scheduler.get("x") is None


def test_multiple_updates_still_keep_each_tasks_first_active_order():
    scheduler = TaskScheduler()

    scheduler.schedule("alpha", 2, 7, "alpha-1")
    scheduler.schedule("beta", 2, 7, "beta-1")
    scheduler.schedule("gamma", 2, 7, "gamma")
    scheduler.schedule("beta", 2, 7, "beta-2")
    scheduler.schedule("alpha", 2, 7, "alpha-2")

    assert scheduler.peek_ready(7) == [
        ("alpha", "alpha-2"),
        ("beta", "beta-2"),
        ("gamma", "gamma"),
    ]


def test_zero_limit_returns_empty_and_does_not_remove_ready_tasks():
    scheduler = TaskScheduler()

    scheduler.schedule("ready", 1, 0, "R")

    assert scheduler.peek_ready(0, limit=0) == []
    assert len(scheduler) == 1
    assert scheduler.pop_ready(0, limit=0) == []
    assert len(scheduler) == 1
    assert scheduler.pop_ready(0) == [("ready", "R")]
    assert len(scheduler) == 0


def test_validation_errors_do_not_mutate_existing_state():
    scheduler = TaskScheduler()
    scheduler.schedule("ok", 1, 1, "payload")

    with pytest.raises(ValueError):
        scheduler.schedule("", 1, 1)

    with pytest.raises(TypeError):
        scheduler.schedule("bad_priority", True, 1)

    with pytest.raises(TypeError):
        scheduler.schedule("bad_due", 1, False)

    with pytest.raises(ValueError):
        scheduler.peek_ready(1, limit=-1)

    with pytest.raises(ValueError):
        scheduler.postpone("ok", -1)

    assert len(scheduler) == 1
    assert scheduler.get("ok") == (1, 1, "payload")
    assert scheduler.pop_ready(1) == [("ok", "payload")]


def test_popped_task_can_be_scheduled_again_as_new_active_task():
    scheduler = TaskScheduler()

    scheduler.schedule("x", 3, 1, "first-x")
    assert scheduler.pop_ready(1) == [("x", "first-x")]

    scheduler.schedule("y", 3, 1, "y")
    scheduler.schedule("x", 3, 1, "second-x")

    assert scheduler.pop_ready(1) == [("y", "y"), ("x", "second-x")]


def test_complex_mixed_scenario_combines_update_postpone_cancel_limit_and_ordering():
    scheduler = TaskScheduler()

    scheduler.schedule("red", 2, 10, "R1")
    scheduler.schedule("blue", 2, 10, "B")
    scheduler.schedule("green", 5, 8, "G")
    scheduler.postpone("green", 5)
    scheduler.schedule("red", 2, 10, "R2")
    scheduler.schedule("yellow", 2, 9, "Y")

    assert scheduler.peek_ready(10) == [
        ("yellow", "Y"),
        ("red", "R2"),
        ("blue", "B"),
    ]

    assert scheduler.pop_ready(10, limit=2) == [("yellow", "Y"), ("red", "R2")]
    assert len(scheduler) == 2

    assert scheduler.cancel("blue") is True
    assert scheduler.pop_ready(20) == [("green", "G")]
    assert len(scheduler) == 0
