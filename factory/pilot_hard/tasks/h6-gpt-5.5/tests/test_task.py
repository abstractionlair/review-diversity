import pytest

from solution import RetryQueue


def test_priority_then_fifo_reservation_order():
    q = RetryQueue()
    q.put("a", "A", priority=5)
    q.put("b", "B", priority=1)
    q.put("c", "C", priority=1)

    assert q.reserve("w1", lease=10) == ("b", "B", 0)
    assert q.reserve("w2", lease=10) == ("c", "C", 0)
    assert q.reserve("w3", lease=10) == ("a", "A", 0)
    assert q.reserve("w4", lease=10) is None


def test_delayed_jobs_become_ready_after_advance():
    q = RetryQueue()
    q.put("slow", "S", priority=0, delay=5)
    q.put("fast", "F", priority=10)

    assert q.peek_ready() == "fast"
    assert q.ready_count() == 1
    assert q.advance(4) == []
    assert q.peek_ready() == "fast"
    assert q.reserve("w", lease=20) == ("fast", "F", 0)

    assert q.advance(1) == []
    assert q.peek_ready() == "slow"
    assert q.ready_count() == 1
    assert q.reserve("w", lease=20) == ("slow", "S", 0)


def test_put_updates_pending_job_and_resets_fifo_without_resetting_attempts():
    q = RetryQueue()
    q.put("a", "old", priority=1)
    q.put("b", "bee", priority=1)
    q.put("a", "new", priority=1)

    assert q.reserve("w", lease=10) == ("b", "bee", 0)
    assert q.reserve("w", lease=10) == ("a", "new", 0)


def test_peek_ready_does_not_reserve_or_change_order():
    q = RetryQueue()
    q.put("a", "A", priority=2)
    q.put("b", "B", priority=2)

    assert q.peek_ready() == "a"
    assert q.peek_ready() == "a"
    assert q.ready_count() == 2
    assert q.reserve("w", lease=5) == ("a", "A", 0)
    assert q.peek_ready() == "b"


def test_complete_removes_only_in_flight_jobs():
    q = RetryQueue()
    q.put("a", "A")
    q.put("b", "B")

    assert q.complete("a") is False
    assert q.reserve("w", lease=5) == ("a", "A", 0)
    assert q.complete("a") is True
    assert "a" not in q
    assert len(q) == 1
    assert q.complete("a") is False
    assert q.reserve("w", lease=5) == ("b", "B", 0)


def test_fail_requeues_after_older_ready_job_and_increments_attempts():
    q = RetryQueue()
    q.put("a", "A", priority=1)
    q.put("b", "B", priority=1)

    assert q.reserve("w", lease=10) == ("a", "A", 0)
    assert q.fail("a") is True

    status = q.status("a")
    assert status["state"] == "pending"
    assert status["attempts"] == 1
    assert status["available_at"] == 0

    assert q.reserve("w", lease=10) == ("b", "B", 0)
    assert q.reserve("w", lease=10) == ("a", "A", 1)


def test_fail_can_delay_and_change_priority():
    q = RetryQueue()
    q.put("a", "A", priority=5)
    q.put("b", "B", priority=9)

    assert q.reserve("w", lease=10) == ("a", "A", 0)
    assert q.fail("a", delay=3, priority=1) is True

    assert q.peek_ready() == "b"
    assert q.reserve("w", lease=10) == ("b", "B", 0)

    assert q.advance(3) == []
    assert q.peek_ready() == "a"
    assert q.reserve("w", lease=10) == ("a", "A", 1)


def test_lease_expiration_requeues_and_increments_attempts():
    q = RetryQueue()
    q.put("a", "A", priority=1)
    q.put("b", "B", priority=1)

    assert q.reserve("w", lease=5) == ("a", "A", 0)
    assert q.advance(4) == []
    assert q.ready_count() == 1

    assert q.advance(1) == ["a"]
    assert q.status("a")["attempts"] == 1
    assert q.status("a")["state"] == "pending"

    assert q.reserve("w", lease=5) == ("b", "B", 0)
    assert q.reserve("w", lease=5) == ("a", "A", 1)


def test_multiple_lease_expirations_are_ordered_and_go_behind_existing_ready_jobs():
    q = RetryQueue()
    q.put("a", "A", priority=1)
    q.put("b", "B", priority=1)
    q.put("c", "C", priority=1)

    assert q.reserve("w1", lease=10) == ("a", "A", 0)
    assert q.reserve("w2", lease=5) == ("b", "B", 0)
    assert q.ready_count() == 1

    assert q.advance(10) == ["b", "a"]

    assert q.reserve("w3", lease=10) == ("c", "C", 0)
    assert q.reserve("w3", lease=10) == ("b", "B", 1)
    assert q.reserve("w3", lease=10) == ("a", "A", 1)


def test_cancel_removes_pending_and_in_flight_jobs():
    q = RetryQueue()
    q.put("pending", "P")
    q.put("flight", "F")

    assert q.cancel("pending") is True
    assert "pending" not in q

    assert q.reserve("w", lease=5) == ("flight", "F", 0)
    assert q.cancel("flight") is True
    assert len(q) == 0
    assert q.complete("flight") is False
    assert q.cancel("missing") is False
    assert q.reserve("w", lease=5) is None


def test_len_contains_ready_count_and_status_fields():
    q = RetryQueue(start=10)
    q.put("x", {"v": 1}, priority=3, delay=2)
    q.put("y", "Y", priority=1)

    assert len(q) == 2
    assert "x" in q
    assert q.reserve("worker-1", lease=7) == ("y", "Y", 0)
    assert q.ready_count() == 0

    y_status = q.status("y")
    assert y_status == {
        "job_id": "y",
        "payload": "Y",
        "priority": 1,
        "attempts": 0,
        "state": "in_flight",
        "available_at": None,
        "worker": "worker-1",
        "lease_until": 17,
    }

    assert q.advance(2) == []
    assert q.ready_count() == 1
    x_status = q.status("x")
    assert x_status["state"] == "pending"
    assert x_status["available_at"] == 12

    assert q.complete("y") is True
    assert len(q) == 1


def test_status_returns_copy_not_live_state():
    q = RetryQueue()
    q.put("a", ["original"], priority=4)

    s = q.status("a")
    s["priority"] = -100
    s["state"] = "in_flight"

    assert q.status("a")["priority"] == 4
    assert q.status("a")["state"] == "pending"


def test_expired_job_can_be_updated_and_keeps_attempt_count_but_gets_new_fifo_position():
    q = RetryQueue()
    q.put("a", "A", priority=2)
    q.put("b", "B", priority=2)

    assert q.reserve("w", lease=1) == ("a", "A", 0)
    assert q.advance(1) == ["a"]
    q.put("a", "A2", priority=2)

    assert q.reserve("w", lease=5) == ("b", "B", 0)
    assert q.reserve("w", lease=5) == ("a", "A2", 1)


def test_invalid_arguments_and_in_flight_put_error():
    with pytest.raises(ValueError):
        RetryQueue(start=-1)

    q = RetryQueue()

    with pytest.raises(ValueError):
        q.put("bad-delay", delay=-1)

    with pytest.raises(ValueError):
        q.reserve("w", lease=0)

    with pytest.raises(ValueError):
        q.advance(-1)

    q.put("a", "A")
    assert q.reserve("w", lease=5) == ("a", "A", 0)

    with pytest.raises(ValueError):
        q.put("a", "new")

    assert q.fail("missing") is False
