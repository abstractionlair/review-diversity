import math
import pytest
from solution import RateLimiter


# ── helpers ──────────────────────────────────────────────────────────────────

def make_limiter(capacity=5, refill_rate=1.0, window=10.0):
    return RateLimiter(capacity=capacity, refill_rate=refill_rate, window=window)


# ── basic token mechanics ─────────────────────────────────────────────────────

def test_empty_tick_no_requests():
    """tick with no pending requests returns empty list and accumulates tokens."""
    rl = make_limiter(capacity=3, refill_rate=1.0, window=10.0)
    result = rl.tick(now=2.0)
    assert result == []
    assert rl.pending_count() == 0


def test_tokens_capped_at_capacity():
    """Tokens do not exceed capacity even after long idle period."""
    rl = make_limiter(capacity=3, refill_rate=2.0, window=10.0)
    # After 100 seconds, tokens = min(3, 0 + 200) = 3
    rl.add_request("x", priority=1, now=0.0)
    rl.add_request("y", priority=1, now=0.0)
    rl.add_request("z", priority=1, now=0.0)
    rl.add_request("w", priority=1, now=0.0)
    granted = rl.tick(now=100.0)
    # Only 3 tokens available (capped), so only 3 grants
    assert len(granted) == 3
    assert rl.pending_count() == 1


def test_fractional_tokens_floor():
    """Only floor(tokens) grants are made; fractional part is retained."""
    rl = make_limiter(capacity=10, refill_rate=1.0, window=10.0)
    rl.add_request("a", priority=1, now=0.0)
    rl.add_request("b", priority=1, now=0.0)
    # tick at 1.5s → tokens = 1.5 → floor = 1
    granted = rl.tick(now=1.5)
    assert len(granted) == 1
    assert rl.pending_count() == 1
    # tick at 2.0s → elapsed=0.5 → tokens = 0.5 + 0.5 = 1.0 → floor = 1
    granted2 = rl.tick(now=2.0)
    assert len(granted2) == 1
    assert rl.pending_count() == 0


def test_first_tick_at_zero_no_tokens():
    """First tick at now=0.0 gives 0 tokens (elapsed=0)."""
    rl = make_limiter(capacity=5, refill_rate=10.0, window=10.0)
    rl.add_request("a", priority=5, now=0.0)
    granted = rl.tick(now=0.0)
    assert granted == []
    assert rl.pending_count() == 1


# ── priority and tie-breaking ─────────────────────────────────────────────────

def test_priority_ordering():
    """Higher priority requests are granted first."""
    rl = make_limiter(capacity=10, refill_rate=10.0, window=10.0)
    rl.add_request("low", priority=1, now=0.0)
    rl.add_request("high", priority=9, now=0.0)
    rl.add_request("med", priority=5, now=0.0)
    granted = rl.tick(now=1.0)
    assert granted == ["high", "med", "low"]


def test_tiebreak_submission_time():
    """Same priority: earlier submission time wins."""
    rl = make_limiter(capacity=10, refill_rate=10.0, window=10.0)
    rl.add_request("late", priority=3, now=2.0)
    rl.add_request("early", priority=3, now=1.0)
    granted = rl.tick(now=5.0)
    assert granted == ["early", "late"]


def test_tiebreak_request_id_lexicographic():
    """Same priority and same submission time: lexicographic request_id wins."""
    rl = make_limiter(capacity=10, refill_rate=10.0, window=10.0)
    rl.add_request("zebra", priority=2, now=1.0)
    rl.add_request("apple", priority=2, now=1.0)
    rl.add_request("mango", priority=2, now=1.0)
    granted = rl.tick(now=5.0)
    assert granted == ["apple", "mango", "zebra"]


def test_tiebreak_mixed():
    """Mixed priorities and tie-breaking: comprehensive ordering test."""
    rl = make_limiter(capacity=10, refill_rate=10.0, window=10.0)
    rl.add_request("b_hi", priority=5, now=1.0)
    rl.add_request("a_hi", priority=5, now=1.0)
    rl.add_request("c_lo", priority=1, now=0.5)
    rl.add_request("d_lo", priority=1, now=1.5)
    granted = rl.tick(now=5.0)
    # p=5: a_hi(t=1.0) and b_hi(t=1.0) → same time, lex: a_hi < b_hi
    # p=1: c_lo(t=0.5) < d_lo(t=1.5)
    assert granted == ["a_hi", "b_hi", "c_lo", "d_lo"]


# ── cancel ────────────────────────────────────────────────────────────────────

def test_cancel_pending():
    """Cancelling a pending request removes it from the queue."""
    rl = make_limiter(capacity=5, refill_rate=1.0, window=10.0)
    rl.add_request("r1", priority=1, now=0.0)
    rl.add_request("r2", priority=2, now=0.0)
    assert rl.cancel("r1") is True
    assert rl.pending_count() == 1
    granted = rl.tick(now=2.0)
    assert granted == ["r2"]


def test_cancel_nonexistent_returns_false():
    """Cancelling unknown or already-granted request returns False."""
    rl = make_limiter(capacity=5, refill_rate=2.0, window=10.0)
    rl.add_request("r1", priority=1, now=0.0)
    rl.tick(now=1.0)  # grants r1
    assert rl.cancel("r1") is False
    assert rl.cancel("never_added") is False


# ── duplicate add_request ─────────────────────────────────────────────────────

def test_duplicate_pending_raises():
    """Adding a request that is already pending raises ValueError."""
    rl = make_limiter()
    rl.add_request("dup", priority=1, now=0.0)
    with pytest.raises(ValueError):
        rl.add_request("dup", priority=2, now=1.0)


def test_readd_after_grant_ok():
    """Re-adding a request_id after it has been granted is allowed."""
    rl = make_limiter(capacity=5, refill_rate=2.0, window=10.0)
    rl.add_request("r", priority=1, now=0.0)
    rl.tick(now=1.0)  # grants r
    # Should not raise
    rl.add_request("r", priority=1, now=2.0)
    assert rl.pending_count() == 1


def test_readd_after_cancel_ok():
    """Re-adding a request_id after it has been cancelled is allowed."""
    rl = make_limiter(capacity=5, refill_rate=2.0, window=10.0)
    rl.add_request("r", priority=1, now=0.0)
    rl.cancel("r")
    rl.add_request("r", priority=3, now=1.0)
    assert rl.pending_count() == 1


# ── get_granted_count sliding window ─────────────────────────────────────────

def test_sliding_window_basic():
    """get_granted_count returns only grants within (now-window, now]."""
    rl = make_limiter(capacity=10, refill_rate=10.0, window=5.0)
    rl.add_request("a", priority=1, now=0.0)
    rl.add_request("b", priority=1, now=0.0)
    rl.tick(now=1.0)   # grants a, b at t=1.0 (tokens = 10*1 = 10, floor=10)
    # window=5.0; at now=5.0: window is (0, 5] → both grants at t=1.0 included
    assert rl.get_granted_count(now=5.0) == 2
    # at now=6.0: window is (1, 6] → t=1.0 is NOT included (exclusive left)
    assert rl.get_granted_count(now=6.0) == 0


def test_sliding_window_boundary_exclusive():
    """Grant at exactly now-window is excluded (open left boundary)."""
    rl = make_limiter(capacity=10, refill_rate=10.0, window=3.0)
    rl.add_request("x", priority=1, now=0.0)
    rl.tick(now=1.0)  # grants x at t=1.0
    # now=4.0: window=(1.0, 4.0] → t=1.0 is NOT inside (open left)
    assert rl.get_granted_count(now=4.0) == 0
    # now=3.999: window=(0.999, 3.999] → t=1.0 IS inside
    assert rl.get_granted_count(now=3.999) == 1


# ── interaction tests ─────────────────────────────────────────────────────────

def test_interaction_cancel_then_tick_priority():
    """Cancelling the top-priority request changes which request is granted."""
    rl = make_limiter(capacity=2, refill_rate=1.0, window=10.0)
    rl.add_request("top", priority=10, now=0.0)
    rl.add_request("mid", priority=5, now=0.0)
    rl.add_request("bot", priority=1, now=0.0)
    rl.cancel("top")
    # 2 tokens after 2 seconds
    granted = rl.tick(now=2.0)
    assert granted == ["mid", "bot"]
    assert rl.pending_count() == 0


def test_interaction_partial_grant_across_ticks():
    """Tokens accumulate across ticks; priority ordering respected across multiple ticks."""
    rl = make_limiter(capacity=5, refill_rate=1.0, window=20.0)
    # Add 3 requests; only 1 token available at t=1.0
    rl.add_request("hi", priority=3, now=0.0)
    rl.add_request("mid", priority=2, now=0.0)
    rl.add_request("lo", priority=1, now=0.0)

    granted1 = rl.tick(now=1.0)   # 1 token → grants "hi"
    assert granted1 == ["hi"]
    assert rl.pending_count() == 2

    granted2 = rl.tick(now=2.0)   # 1 more token → grants "mid"
    assert granted2 == ["mid"]
    assert rl.pending_count() == 1

    granted3 = rl.tick(now=3.0)   # 1 more token → grants "lo"
    assert granted3 == ["lo"]
    assert rl.pending_count() == 0

    # All three should be in the window (now=3.0, window=20 → (−17, 3])
    assert rl.get_granted_count(now=3.0) == 3


def test_interaction_window_and_refill_and_priority():
    """get_granted_count, token refill, and priority all interact correctly."""
    rl = make_limiter(capacity=3, refill_rate=1.0, window=4.0)
    rl.add_request("a", priority=2, now=0.0)
    rl.add_request("b", priority=1, now=0.0)
    rl.tick(now=2.0)   # tokens=2 → grant a(p=2), b(p=1) at t=2.0
    assert rl.get_granted_count(now=2.0) == 2   # window (−2, 2] → both in

    rl.add_request("c", priority=3, now=2.0)
    rl.add_request("d", priority=1, now=2.0)
    rl.tick(now=4.0)   # elapsed=2 → tokens=2 → grant c(p=3), d(p=1) at t=4.0
    # window=(0, 4]: a,b at t=2.0 → inside; c,d at t=4.0 → inside
    assert rl.get_granted_count(now=4.0) == 4

    # window=(2, 6]: a,b at t=2.0 → NOT inside (open left); c,d at t=4.0 → inside
    assert rl.get_granted_count(now=6.0) == 2


def test_interaction_tick_backward_raises():
    """tick with now < last tick raises ValueError."""
    rl = make_limiter()
    rl.tick(now=5.0)
    with pytest.raises(ValueError):
        rl.tick(now=3.0)


def test_interaction_full_scenario():
    """End-to-end scenario: add, cancel, tick, re-add, tick, check window."""
    rl = RateLimiter(capacity=3, refill_rate=1.0, window=5.0)

    rl.add_request("r1", priority=1, now=0.0)
    rl.add_request("r2", priority=3, now=0.0)
    rl.add_request("r3", priority=2, now=0.0)

    # Cancel r2 (highest priority)
    rl.cancel("r2")
    assert rl.pending_count() == 2

    # tick at t=2.0 → 2 tokens → grant r3(p=2), r1(p=1)
    granted = rl.tick(now=2.0)
    assert granted == ["r3", "r1"]
    assert rl.pending_count() == 0

    # Re-add r2 with same id (was cancelled, not pending)
    rl.add_request("r2", priority=5, now=3.0)
    assert rl.pending_count() == 1

    # tick at t=4.0 → elapsed=2 → tokens=1 → grant r2
    granted2 = rl.tick(now=4.0)
    assert granted2 == ["r2"]

    # Sliding window at now=6.0, window=5 → (1.0, 6.0]
    # r3 and r1 granted at t=2.0 → inside; r2 granted at t=4.0 → inside
    assert rl.get_granted_count(now=6.0) == 3

    # Sliding window at now=7.0 → (2.0, 7.0]
    # r3 and r1 at t=2.0 → NOT inside (open left); r2 at t=4.0 → inside
    assert rl.get_granted_count(now=7.0) == 1
