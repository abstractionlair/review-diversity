import pytest
from solution import RateLimiter


# ── helpers ──────────────────────────────────────────────────────────────────

def make_rl(capacity=4, refill_rate=1.0, t0=0.0):
    return RateLimiter(capacity=capacity, refill_rate=refill_rate, current_time=t0)


# ── basic construction ────────────────────────────────────────────────────────

def test_initial_tokens_equal_capacity():
    rl = make_rl(capacity=5)
    s = rl.status(current_time=0.0)
    assert s["tokens"] == 5
    assert s["queued"] == 0
    assert s["served"] == 0


def test_submit_consumes_token_and_returns_true():
    rl = make_rl(capacity=3)
    assert rl.submit("req1", priority=1, current_time=0.0) is True
    s = rl.status(current_time=0.0)
    assert s["tokens"] == 2
    assert s["served"] == 1


def test_submit_enqueues_when_no_tokens():
    rl = make_rl(capacity=1)
    assert rl.submit("A", priority=1, current_time=0.0) is True   # consumes last token
    assert rl.submit("B", priority=2, current_time=0.0) is False  # enqueued
    s = rl.status(current_time=0.0)
    assert s["tokens"] == 0
    assert s["queued"] == 1
    assert s["served"] == 1


# ── refill logic ──────────────────────────────────────────────────────────────

def test_refill_uses_floor():
    rl = make_rl(capacity=10, refill_rate=1.0)
    # Drain all tokens first
    for i in range(10):
        rl.submit(f"r{i}", priority=1, current_time=0.0)
    assert rl.status(current_time=0.0)["tokens"] == 0

    # 1.5 seconds later → floor(1.5) = 1 token
    s = rl.status(current_time=1.5)
    assert s["tokens"] == 1


def test_refill_floor_two_tokens():
    rl = make_rl(capacity=10, refill_rate=1.0)
    for i in range(10):
        rl.submit(f"r{i}", priority=1, current_time=0.0)

    s = rl.status(current_time=2.0)
    assert s["tokens"] == 2


def test_refill_capped_at_capacity():
    rl = make_rl(capacity=3, refill_rate=1.0)
    # Drain all
    for i in range(3):
        rl.submit(f"r{i}", priority=1, current_time=0.0)
    # Wait a very long time
    s = rl.status(current_time=1000.0)
    assert s["tokens"] == 3


# ── fractional accumulation (last_update_time behavior) ──────────────────────

def test_fractional_accumulation_preserved():
    """
    If only 0.4 tokens have accumulated, last_update_time must NOT advance.
    Then at t=0.8 (another 0.4 elapsed from same base), still 0 new whole tokens.
    At t=1.0, floor(1.0) = 1 whole token added.
    """
    rl = make_rl(capacity=5, refill_rate=1.0)
    # Drain all tokens
    for i in range(5):
        rl.submit(f"r{i}", priority=1, current_time=0.0)

    # t=0.4: 0 new whole tokens
    assert rl.status(current_time=0.4)["tokens"] == 0
    # t=0.8: still 0 (last_update_time still 0.0, floor(0.8)=0)
    assert rl.status(current_time=0.8)["tokens"] == 0
    # t=1.0: floor(1.0)=1 token added
    assert rl.status(current_time=1.0)["tokens"] == 1


def test_fractional_accumulation_across_submit_calls():
    """
    Submitting at t=0.6 should not advance last_update_time (floor(0.6)=0).
    So at t=1.0, we accumulate from the original t=0, giving floor(1.0)=1 token.
    """
    rl = make_rl(capacity=5, refill_rate=1.0)
    for i in range(5):
        rl.submit(f"r{i}", priority=1, current_time=0.0)

    # t=0.6: no whole token, last_update_time stays 0.0
    result = rl.submit("late", priority=1, current_time=0.6)
    assert result is False  # still 0 tokens

    # t=1.0: floor(1.0 - 0.0) = 1 token → can serve
    result2 = rl.submit("late2", priority=1, current_time=1.0)
    assert result2 is True


# ── priority and tie-breaking ─────────────────────────────────────────────────

def test_priority_ordering_in_drain():
    """Interaction: submit enqueues, drain must respect priority."""
    rl = make_rl(capacity=1)
    rl.submit("first", priority=1, current_time=0.0)  # served immediately
    # Now 0 tokens; enqueue in reverse priority order
    rl.submit("low", priority=5, current_time=0.0)
    rl.submit("high", priority=1, current_time=0.0)
    rl.submit("mid", priority=3, current_time=0.0)

    # Refill 3 tokens at t=3.0
    served = rl.drain(3, current_time=3.0)
    assert served == ["high", "mid", "low"]


def test_tiebreak_by_arrival_order():
    """Interaction: equal-priority requests must come out in submission order."""
    rl = make_rl(capacity=1)
    rl.submit("seed", priority=0, current_time=0.0)  # consumes token
    # Enqueue three equal-priority requests
    rl.submit("X", priority=2, current_time=0.0)
    rl.submit("Y", priority=2, current_time=0.0)
    rl.submit("Z", priority=2, current_time=0.0)

    served = rl.drain(3, current_time=3.0)
    assert served == ["X", "Y", "Z"]


def test_mixed_priority_and_tiebreak():
    """Interaction: mix of priorities with ties."""
    rl = make_rl(capacity=1)
    rl.submit("seed", priority=0, current_time=0.0)
    rl.submit("B", priority=2, current_time=0.0)
    rl.submit("A", priority=1, current_time=0.0)
    rl.submit("C", priority=2, current_time=0.0)
    rl.submit("D", priority=1, current_time=0.0)

    served = rl.drain(4, current_time=4.0)
    assert served == ["A", "D", "B", "C"]


# ── drain interactions ────────────────────────────────────────────────────────

def test_drain_stops_when_tokens_exhausted():
    """Interaction: drain, token count, and queue all interact."""
    rl = make_rl(capacity=2)
    rl.submit("s1", priority=1, current_time=0.0)
    rl.submit("s2", priority=1, current_time=0.0)
    # 0 tokens now; enqueue 3
    rl.submit("Q1", priority=1, current_time=0.0)
    rl.submit("Q2", priority=1, current_time=0.0)
    rl.submit("Q3", priority=1, current_time=0.0)

    # Refill 2 tokens at t=2.0
    served = rl.drain(3, current_time=2.0)
    assert len(served) == 2
    assert served == ["Q1", "Q2"]

    s = rl.status(current_time=2.0)
    assert s["tokens"] == 0
    assert s["queued"] == 1
    assert s["served"] == 4   # 2 from submit + 2 from drain


def test_queue_snapshot_order_and_no_side_effects():
    """Interaction: snapshot must reflect enqueue order and not mutate state."""
    rl = make_rl(capacity=1)
    rl.submit("seed", priority=0, current_time=0.0)
    rl.submit("C", priority=3, current_time=0.0)
    rl.submit("A", priority=1, current_time=0.0)
    rl.submit("B", priority=2, current_time=0.0)
    rl.submit("A2", priority=1, current_time=0.0)

    snap = rl.queue_snapshot()
    assert snap == [(1, "A"), (1, "A2"), (2, "B"), (3, "C")]

    # Calling snapshot again must return the same result (no mutation)
    snap2 = rl.queue_snapshot()
    assert snap2 == snap

    # Queue length must still be 4
    assert rl.status(current_time=0.0)["queued"] == 4


def test_served_counter_across_submit_and_drain():
    """Interaction: served counter must accumulate from both submit and drain."""
    rl = make_rl(capacity=3, refill_rate=2.0)
    rl.submit("A", priority=1, current_time=0.0)
    rl.submit("B", priority=1, current_time=0.0)
    rl.submit("C", priority=1, current_time=0.0)
    # 0 tokens; enqueue 2
    rl.submit("D", priority=1, current_time=0.0)
    rl.submit("E", priority=1, current_time=0.0)

    # At t=1.0: floor(2.0 * 1.0) = 2 tokens
    drained = rl.drain(2, current_time=1.0)
    assert len(drained) == 2

    s = rl.status(current_time=1.0)
    assert s["served"] == 5
    assert s["tokens"] == 0
    assert s["queued"] == 0


def test_full_interaction_scenario():
    """
    Full end-to-end: submit, partial drain, refill, drain again, check status.
    Tests that submit/drain/status/queue_snapshot all interact correctly.
    """
    rl = RateLimiter(capacity=3, refill_rate=1.0, current_time=0.0)

    # Use all 3 tokens
    assert rl.submit("R1", priority=2, current_time=0.0) is True
    assert rl.submit("R2", priority=1, current_time=0.0) is True
    assert rl.submit("R3", priority=3, current_time=0.0) is True

    # Enqueue 4 more
    assert rl.submit("Q1", priority=2, current_time=0.0) is False
    assert rl.submit("Q2", priority=1, current_time=0.0) is False
    assert rl.submit("Q3", priority=2, current_time=0.0) is False
    assert rl.submit("Q4", priority=1, current_time=0.0) is False

    snap = rl.queue_snapshot()
    assert snap == [(1, "Q2"), (1, "Q4"), (2, "Q1"), (2, "Q3")]

    # t=2.0: 2 tokens refilled → drain 2
    d1 = rl.drain(2, current_time=2.0)
    assert d1 == ["Q2", "Q4"]

    # t=4.0: 2 more tokens → drain remaining 2
    d2 = rl.drain(5, current_time=4.0)
    assert d2 == ["Q1", "Q3"]

    s = rl.status(current_time=4.0)
    assert s["served"] == 7
    assert s["queued"] == 0
    assert s["tokens"] == 0
