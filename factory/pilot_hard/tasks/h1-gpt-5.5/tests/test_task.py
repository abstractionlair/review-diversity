import pytest

from solution import TimedPriorityRetryQueue


def pop_id(queue, now):
    item = queue.pop(now)
    return None if item is None else item[0]


def test_invalid_max_attempts_and_empty_queue():
    with pytest.raises(ValueError):
        TimedPriorityRetryQueue(0)
    with pytest.raises(ValueError):
        TimedPriorityRetryQueue(-2)

    queue = TimedPriorityRetryQueue()
    assert len(queue) == 0
    assert queue.pop(100) is None
    assert queue.dead_letters() == []


def test_duplicate_active_ids_are_rejected_for_queued_and_in_flight():
    queue = TimedPriorityRetryQueue()
    queue.add("a", "first")
    with pytest.raises(ValueError):
        queue.add("a", "duplicate while queued")

    assert queue.pop(0) == ("a", "first", 1)
    with pytest.raises(ValueError):
        queue.add("a", "duplicate while in flight")

    assert queue.ack("a") is True
    queue.add("a", "reused")
    assert queue.pop(0) == ("a", "reused", 1)


def test_pop_orders_by_priority_then_available_time_then_insertion():
    queue = TimedPriorityRetryQueue()
    queue.add("a", "A", priority=5, available_at=10)
    queue.add("b", "B", priority=7, available_at=5)
    queue.add("c", "C", priority=7, available_at=7)
    queue.add("d", "D", priority=5, available_at=10)

    assert queue.pop(6) == ("b", "B", 1)
    assert queue.ack("b") is True

    assert queue.pop(10) == ("c", "C", 1)
    assert queue.ack("c") is True

    assert queue.pop(10) == ("a", "A", 1)
    assert queue.ack("a") is True

    assert queue.pop(10) == ("d", "D", 1)


def test_future_high_priority_does_not_block_ready_lower_priority():
    queue = TimedPriorityRetryQueue()
    queue.add("future", priority=100, available_at=50)
    queue.add("ready", priority=1, available_at=0)

    assert pop_id(queue, 10) == "ready"
    assert queue.ack("ready") is True
    assert queue.pop(49) is None
    assert pop_id(queue, 50) == "future"


def test_queued_reprioritize_changes_order_and_refreshes_tie_breaker():
    queue = TimedPriorityRetryQueue()
    queue.add("a", priority=1)
    queue.add("b", priority=1)
    queue.add("c", priority=2)

    assert queue.reprioritize("a", 2) is True

    assert pop_id(queue, 0) == "c"
    assert queue.ack("c") is True
    assert pop_id(queue, 0) == "a"
    assert queue.ack("a") is True
    assert pop_id(queue, 0) == "b"


def test_reprioritize_to_same_priority_still_moves_queued_job_after_ties():
    queue = TimedPriorityRetryQueue()
    queue.add("a", priority=3)
    queue.add("b", priority=3)

    assert queue.reprioritize("a", 3) is True

    assert pop_id(queue, 0) == "b"
    assert queue.ack("b") is True
    assert pop_id(queue, 0) == "a"


def test_fail_requeues_with_delay_priority_delta_and_next_attempt_number():
    queue = TimedPriorityRetryQueue(max_attempts=3)
    queue.add("retry", "R", priority=5)
    assert queue.pop(0) == ("retry", "R", 1)

    assert queue.fail("retry", now=0, delay=10, priority_delta=-3) is True

    queue.add("peer", "P", priority=1)
    assert queue.pop(9) == ("peer", "P", 1)
    assert queue.ack("peer") is True
    assert queue.pop(9) is None

    assert queue.pop(10) == ("retry", "R", 2)


def test_failed_job_receives_fresh_requeue_order_after_existing_ties():
    queue = TimedPriorityRetryQueue(max_attempts=3)
    queue.add("a", priority=5)
    queue.add("b", priority=5)

    assert pop_id(queue, 0) == "a"
    assert queue.fail("a", now=0, delay=0) is True

    assert pop_id(queue, 0) == "b"
    assert queue.ack("b") is True
    assert pop_id(queue, 0) == "a"


def test_dead_letter_after_max_attempts_and_dead_letters_are_copied():
    queue = TimedPriorityRetryQueue(max_attempts=2)
    queue.add("a", {"payload": 1}, priority=4)

    assert queue.pop(0) == ("a", {"payload": 1}, 1)
    assert queue.fail("a", now=0) is True
    assert queue.pop(0) == ("a", {"payload": 1}, 2)
    assert queue.fail("a", now=0) is True

    assert len(queue) == 0
    assert queue.pop(0) is None
    assert queue.dead_letters() == [("a", {"payload": 1}, 2)]

    external = queue.dead_letters()
    external.append(("extra", None, 99))
    assert queue.dead_letters() == [("a", {"payload": 1}, 2)]
    assert queue.fail("a", now=0) is False


def test_cancel_queued_removes_job_and_allows_id_reuse():
    queue = TimedPriorityRetryQueue()
    queue.add("a", "old", priority=10)
    assert len(queue) == 1
    assert queue.cancel("a") is True
    assert queue.cancel("a") is False
    assert len(queue) == 0

    queue.add("a", "new", priority=1)
    assert queue.pop(0) == ("a", "new", 1)


def test_cancel_in_flight_prevents_later_ack_or_fail():
    queue = TimedPriorityRetryQueue()
    queue.add("a", "payload")
    assert queue.pop(0) == ("a", "payload", 1)

    assert queue.cancel("a") is True
    assert queue.ack("a") is False
    assert queue.fail("a", now=0) is False
    assert len(queue) == 0
    assert queue.dead_letters() == []

    queue.add("a", "again")
    assert queue.pop(0) == ("a", "again", 1)


def test_ack_of_queued_or_unknown_job_is_false_and_does_not_remove():
    queue = TimedPriorityRetryQueue()
    queue.add("a", priority=2)

    assert queue.ack("a") is False
    assert queue.ack("missing") is False
    assert queue.pop(0) == ("a", None, 1)


def test_in_flight_jobs_are_not_popped_again_until_failed():
    queue = TimedPriorityRetryQueue()
    queue.add("a", priority=5)
    queue.add("b", priority=4)

    assert pop_id(queue, 0) == "a"
    assert pop_id(queue, 0) == "b"
    assert queue.pop(0) is None

    assert queue.fail("a", now=0, delay=0) is True
    assert pop_id(queue, 0) == "a"


def test_negative_fail_delay_raises_without_changing_in_flight_state():
    queue = TimedPriorityRetryQueue()
    queue.add("a", priority=1)
    assert queue.pop(0) == ("a", None, 1)

    with pytest.raises(ValueError):
        queue.fail("a", now=0, delay=-1)

    assert queue.ack("a") is True
    assert len(queue) == 0


def test_reprioritize_in_flight_affects_priority_when_failed_back_to_queue():
    queue = TimedPriorityRetryQueue(max_attempts=3)
    queue.add("target", "T", priority=1)
    assert queue.pop(0) == ("target", "T", 1)

    queue.add("peer", "P", priority=6)
    assert queue.reprioritize("target", 10) is True
    assert queue.fail("target", now=0, delay=0, priority_delta=-3) is True

    assert queue.pop(0) == ("target", "T", 2)
    assert queue.ack("target") is True
    assert queue.pop(0) == ("peer", "P", 1)


def test_reprioritize_unknown_or_finished_job_returns_false():
    queue = TimedPriorityRetryQueue()
    assert queue.reprioritize("missing", 10) is False

    queue.add("a")
    assert queue.pop(0) == ("a", None, 1)
    assert queue.ack("a") is True
    assert queue.reprioritize("a", 10) is False
