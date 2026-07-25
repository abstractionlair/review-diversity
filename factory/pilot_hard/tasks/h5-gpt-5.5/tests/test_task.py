import pytest

from solution import JobScheduler


def test_add_ready_pop_priority_then_fifo():
    sched = JobScheduler()
    assert sched.add("a", priority=1, payload="A") is True
    assert sched.add("b", priority=1, payload="B") is True
    assert sched.add("c", priority=5, payload="C") is True

    assert sched.peek_ready() == ("c", "C")
    assert sched.peek_ready() == ("c", "C")

    assert sched.pop_ready() == ("c", "C")
    assert sched.pop_ready() == ("a", "A")
    assert sched.pop_ready() == ("b", "B")
    assert sched.pop_ready() is None


def test_delay_and_advance_make_job_ready_at_exact_time():
    sched = JobScheduler(start_time=10)
    assert sched.now == 10
    sched.add("later", priority=3, delay=5, payload={"x": 1})

    assert sched.peek_ready() is None
    assert sched.advance(4) == 14
    assert sched.pop_ready() is None
    assert sched.advance(1) == 15
    assert sched.peek_ready() == ("later", {"x": 1})
    assert sched.pop_ready() == ("later", {"x": 1})


def test_future_high_priority_does_not_block_ready_lower_priority():
    sched = JobScheduler()
    sched.add("future", priority=100, delay=10, payload="future")
    sched.add("ready", priority=0, delay=0, payload="ready")

    assert sched.pop_ready() == ("ready", "ready")
    assert sched.peek_ready() is None

    sched.advance(10)
    assert sched.pop_ready() == ("future", "future")


def test_priority_applies_among_jobs_ready_at_current_time_only():
    sched = JobScheduler()
    sched.add("low-now", priority=1, delay=0, payload="low")
    sched.add("high-later", priority=99, delay=2, payload="high")
    sched.add("mid-now", priority=5, delay=0, payload="mid")

    assert sched.pop_ready() == ("mid-now", "mid")
    assert sched.pop_ready() == ("low-now", "low")
    assert sched.pop_ready() is None

    sched.advance(2)
    assert sched.pop_ready() == ("high-later", "high")


def test_cancel_removes_job_and_is_idempotent():
    sched = JobScheduler()
    sched.add("x", priority=10, payload="X")
    sched.add("y", priority=1, payload="Y")

    assert sched.cancel("x") is True
    assert sched.cancel("x") is False
    assert sched.pop_ready() == ("y", "Y")
    assert sched.pop_ready() is None


def test_add_existing_replaces_and_moves_to_back_of_equal_tie():
    sched = JobScheduler()
    assert sched.add("a", priority=1, payload="old-a") is True
    assert sched.add("b", priority=1, payload="b") is True

    assert sched.add("a", priority=1, payload="new-a") is False

    assert sched.pop_ready() == ("b", "b")
    assert sched.pop_ready() == ("a", "new-a")


def test_reschedule_delay_is_measured_from_current_time():
    sched = JobScheduler()
    sched.add("job", priority=1, delay=10, payload="payload")

    sched.advance(4)
    assert sched.reschedule("job", delay=3) is True

    sched.advance(2)
    assert sched.pop_ready() is None
    sched.advance(1)
    assert sched.pop_ready() == ("job", "payload")


def test_reschedule_can_change_priority_and_payload_to_none():
    sched = JobScheduler()
    sched.add("a", priority=1, payload="old")
    sched.add("b", priority=1, payload="b")

    assert sched.reschedule(
        "a",
        priority=5,
        payload=None,
        replace_payload=True,
    ) is True

    assert sched.pop_ready() == ("a", None)
    assert sched.pop_ready() == ("b", "b")


def test_reschedule_without_field_changes_refreshes_fifo_position():
    sched = JobScheduler()
    sched.add("a", priority=2, payload="A")
    sched.add("b", priority=2, payload="B")

    assert sched.reschedule("a") is True

    assert sched.pop_ready() == ("b", "B")
    assert sched.pop_ready() == ("a", "A")


def test_reschedule_missing_job_returns_false_without_changing_state():
    sched = JobScheduler()
    sched.add("real", priority=4, payload="R")

    assert sched.reschedule("ghost", priority=100, delay=0) is False
    assert sched.pop_ready() == ("real", "R")
    assert sched.pop_ready() is None


def test_cancel_then_readd_same_id_is_new_job():
    sched = JobScheduler()
    sched.add("again", priority=10, payload="old")
    assert sched.cancel("again") is True

    assert sched.add("again", priority=1, payload="new") is True
    assert sched.pop_ready() == ("again", "new")


def test_pending_orders_ready_jobs_before_future_jobs():
    sched = JobScheduler(start_time=5)
    sched.add("future1", priority=1, delay=3, payload="f1")
    sched.add("ready-high", priority=5, delay=0, payload="rh")
    sched.add("future2", priority=10, delay=1, payload="f2")
    sched.add("ready-low", priority=0, delay=0, payload="rl")

    assert sched.pending() == [
        ("ready-high", 5, 5, "rh"),
        ("ready-low", 0, 5, "rl"),
        ("future2", 10, 6, "f2"),
        ("future1", 1, 8, "f1"),
    ]

    assert sched.pop_ready() == ("ready-high", "rh")
    assert sched.pending() == [
        ("ready-low", 0, 5, "rl"),
        ("future2", 10, 6, "f2"),
        ("future1", 1, 8, "f1"),
    ]


def test_validation_errors_for_negative_times_and_empty_ids():
    with pytest.raises(ValueError):
        JobScheduler(start_time=-1)

    sched = JobScheduler()

    with pytest.raises(ValueError):
        sched.add("x", delay=-1)

    with pytest.raises(ValueError):
        sched.advance(-1)

    with pytest.raises(ValueError):
        sched.add("")

    sched.add("real")
    with pytest.raises(ValueError):
        sched.reschedule("real", delay=-5)
