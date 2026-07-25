import pytest
from solution import TimedRateLimiter


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_clock(initial=0.0):
    """Returns a mutable clock: a list [time] and a callable."""
    state = [initial]
    return state, lambda: state[0]


# ---------------------------------------------------------------------------
# Basic construction / single-key basics
# ---------------------------------------------------------------------------

def test_new_key_starts_full():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=10, refill_rate=1.0, clock=clock)
    assert limiter.acquire("x", 10) is True


def test_acquire_depletes_tokens():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=5, refill_rate=1.0, clock=clock)
    assert limiter.acquire("a", 3) is True
    assert limiter.get_tokens("a") == pytest.approx(2.0)


def test_acquire_failure_does_not_consume():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=4, refill_rate=1.0, clock=clock)
    limiter.acquire("a", 4)           # depletes to 0
    result = limiter.acquire("a", 1)  # should fail
    assert result is False
    assert limiter.get_tokens("a") == pytest.approx(0.0)


def test_get_tokens_nonexistent_key_returns_capacity():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=7, refill_rate=1.0, clock=clock)
    assert limiter.get_tokens("ghost") == pytest.approx(7.0)


def test_get_tokens_nonexistent_does_not_create_key():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=5, refill_rate=1.0, clock=clock)
    limiter.get_tokens("phantom")
    assert "phantom" not in limiter.available_keys()


# ---------------------------------------------------------------------------
# Refill behavior
# ---------------------------------------------------------------------------

def test_refill_after_time_passes():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=10, refill_rate=3.0, clock=clock)
    limiter.acquire("a", 10)          # deplete fully
    state[0] = 2.0                    # 2 seconds pass → +6 tokens
    assert limiter.get_tokens("a") == pytest.approx(6.0)


def test_refill_clamped_at_capacity():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=5, refill_rate=10.0, clock=clock)
    limiter.acquire("a", 3)           # 5 → 2 tokens
    state[0] = 5.0                    # would add 50 tokens, clamped to 5
    assert limiter.get_tokens("a") == pytest.approx(5.0)


def test_fractional_token_accumulation_insufficient():
    """0.5 tokens/s, 1 second → 0.5 tokens — not enough for acquire(1)."""
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=5, refill_rate=0.5, clock=clock)
    limiter.acquire("a", 5)           # deplete fully
    state[0] = 1.0                    # +0.5 tokens
    assert limiter.acquire("a", 1) is False
    assert limiter.get_tokens("a") == pytest.approx(0.5)


def test_fractional_token_accumulation_sufficient():
    """0.5 tokens/s, 2 seconds → 1.0 token — enough for acquire(1)."""
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=5, refill_rate=0.5, clock=clock)
    limiter.acquire("a", 5)           # deplete fully
    state[0] = 2.0                    # +1.0 tokens
    assert limiter.acquire("a", 1) is True
    assert limiter.get_tokens("a") == pytest.approx(0.0)


# ---------------------------------------------------------------------------
# get_tokens is non-mutating (interaction test)
# ---------------------------------------------------------------------------

def test_get_tokens_does_not_advance_refill_time():
    """
    Interaction: acquire sets last_refill_time; get_tokens must NOT update it.
    If get_tokens mutated last_refill_time, a subsequent acquire would see
    less refill than expected.
    """
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=10, refill_rate=2.0, clock=clock)
    limiter.acquire("a", 10)          # deplete; last_refill_time = 0.0

    state[0] = 3.0                    # 3 s → +6 tokens if refill from t=0
    _ = limiter.get_tokens("a")       # NON-mutating; should NOT set t=3

    state[0] = 5.0                    # total 5 s from t=0 → +10 → capped at 10
    # If get_tokens had mutated t=3, only 2s of refill (4 tokens) would apply
    assert limiter.acquire("a", 10) is True


# ---------------------------------------------------------------------------
# reset behavior (interaction tests)
# ---------------------------------------------------------------------------

def test_reset_refills_to_capacity():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=6, refill_rate=1.0, clock=clock)
    limiter.acquire("a", 6)           # deplete
    state[0] = 1.0
    limiter.reset("a")                # reset at t=1
    assert limiter.get_tokens("a") == pytest.approx(6.0)


def test_reset_clears_prior_refill_debt():
    """
    Interaction: reset sets last_refill_time=now; subsequent get_tokens
    should see 0 elapsed since reset, not since original creation.
    """
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=5, refill_rate=10.0, clock=clock)
    limiter.acquire("a", 5)           # deplete at t=0
    state[0] = 0.1                    # tiny time passes
    limiter.reset("a")                # reset at t=0.1, last_refill_time=0.1
    # No additional time passes — bucket should still be exactly full
    assert limiter.get_tokens("a") == pytest.approx(5.0)
    # Now advance time slightly
    state[0] = 0.2                    # 0.1 s since reset → +1.0 token, clamped
    assert limiter.get_tokens("a") == pytest.approx(5.0)  # still clamped


def test_reset_creates_new_key():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=3, refill_rate=1.0, clock=clock)
    limiter.reset("newkey")
    assert "newkey" in limiter.available_keys()
    assert limiter.get_tokens("newkey") == pytest.approx(3.0)


# ---------------------------------------------------------------------------
# available_keys (interaction tests)
# ---------------------------------------------------------------------------

def test_available_keys_sorted():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=5, refill_rate=1.0, clock=clock)
    limiter.acquire("zebra", 1)
    limiter.acquire("apple", 1)
    limiter.reset("mango")
    assert limiter.available_keys() == ["apple", "mango", "zebra"]


def test_available_keys_excludes_get_tokens_only():
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=5, refill_rate=1.0, clock=clock)
    limiter.acquire("real", 1)
    limiter.get_tokens("fake")
    assert limiter.available_keys() == ["real"]


# ---------------------------------------------------------------------------
# Multi-key independence (interaction test)
# ---------------------------------------------------------------------------

def test_multiple_keys_independent():
    """
    Interaction: each key must have its own token count AND its own
    last_refill_time. Advancing time and acquiring from one key must not
    affect the other.
    """
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=4, refill_rate=1.0, clock=clock)

    limiter.acquire("x", 4)           # x: 0 tokens at t=0
    limiter.acquire("y", 2)           # y: 2 tokens at t=0

    state[0] = 2.0                    # 2 s passes

    # x gets +2 → 2 tokens
    assert limiter.acquire("x", 2) is True
    assert limiter.get_tokens("x") == pytest.approx(0.0)

    # y gets +2 → 4 tokens (clamped), independent of x
    assert limiter.acquire("y", 4) is True
    assert limiter.get_tokens("y") == pytest.approx(0.0)


def test_acquire_then_refill_then_acquire():
    """
    Full interaction: acquire depletes, time passes, refill applies,
    second acquire succeeds only because of correct refill bookkeeping.
    """
    state, clock = make_clock(0.0)
    limiter = TimedRateLimiter(capacity=8, refill_rate=4.0, clock=clock)

    limiter.acquire("k", 8)           # deplete at t=0
    assert limiter.acquire("k", 1) is False  # nothing refilled yet

    state[0] = 0.5                    # +2 tokens
    assert limiter.acquire("k", 2) is True   # exactly 2 available
    assert limiter.acquire("k", 1) is False  # now 0 tokens again

    state[0] = 1.0                    # 0.5 s since last acquire → +2 tokens
    assert limiter.acquire("k", 2) is True
