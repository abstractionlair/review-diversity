import pytest
from solution import RateLimiter


# ── helpers ──────────────────────────────────────────────────────────────────

def make_rl(*args):
    """Create a RateLimiter and optionally create buckets.
    Each arg is (key, capacity, refill_rate).
    """
    rl = RateLimiter()
    for key, cap, rate in args:
        rl.create_bucket(key, cap, rate)
    return rl


# ── basic creation & initial state ───────────────────────────────────────────

def test_new_bucket_is_full():
    rl = make_rl(("x", 10, 1.0))
    assert rl.get_tokens("x", 0.0) == 10.0


def test_new_bucket_get_stats_initial():
    rl = make_rl(("x", 8, 2.0))
    s = rl.get_stats("x")
    assert s["capacity"] == 8
    assert s["refill_rate"] == 2.0
    assert s["tokens"] == 8.0
    assert s["last_update_time"] == 0.0
    assert s["total_requests"] == 0
    assert s["successful_requests"] == 0


def test_create_duplicate_raises():
    rl = make_rl(("a", 5, 1.0))
    with pytest.raises(ValueError):
        rl.create_bucket("a", 5, 1.0)


def test_create_invalid_capacity_raises():
    rl = RateLimiter()
    with pytest.raises(ValueError):
        rl.create_bucket("k", 0, 1.0)


def test_create_invalid_rate_raises():
    rl = RateLimiter()
    with pytest.raises(ValueError):
        rl.create_bucket("k", 5, 0.0)


# ── request basics ────────────────────────────────────────────────────────────

def test_request_success_and_failure():
    rl = make_rl(("b", 5, 1.0))
    assert rl.request("b", 5, 0.0) is True   # drain completely
    assert rl.request("b", 1, 0.0) is False  # nothing left


def test_request_failed_does_not_consume():
    rl = make_rl(("b", 5, 1.0))
    rl.request("b", 5, 0.0)          # drain to 0
    rl.request("b", 1, 0.0)          # fails — should NOT consume
    # after 3 seconds: 3 * 1.0 = 3 tokens refilled
    assert rl.get_tokens("b", 3.0) == pytest.approx(3.0)


def test_request_missing_key_raises():
    rl = RateLimiter()
    with pytest.raises(KeyError):
        rl.request("nope", 1, 0.0)


def test_request_invalid_tokens_raises():
    rl = make_rl(("b", 5, 1.0))
    with pytest.raises(ValueError):
        rl.request("b", 0, 0.0)


# ── refill logic ──────────────────────────────────────────────────────────────

def test_refill_caps_at_capacity():
    rl = make_rl(("c", 5, 2.0))
    rl.request("c", 5, 0.0)          # drain to 0
    # 10 seconds * 2.0 rate = 20 tokens, but capped at 5
    assert rl.get_tokens("c", 10.0) == pytest.approx(5.0)


def test_partial_refill():
    rl = make_rl(("c", 10, 2.0))
    rl.request("c", 10, 0.0)         # drain to 0
    # 3 seconds * 2.0 = 6 tokens
    assert rl.get_tokens("c", 3.0) == pytest.approx(6.0)


# ── get_tokens is non-mutating (interaction test) ─────────────────────────────

def test_get_tokens_does_not_update_state():
    """get_tokens must NOT update last_update_time.
    If it did, a subsequent request would refill from the peek time,
    producing a wrong (smaller) token count.
    """
    rl = make_rl(("d", 10, 2.0))
    rl.request("d", 10, 0.0)         # drain to 0; last_update_time = 0.0

    # peek at t=3 → would be 6 tokens if state were updated
    peek = rl.get_tokens("d", 3.0)
    assert peek == pytest.approx(6.0)

    # state must be unchanged; request at t=5 refills from t=0, not t=3
    # elapsed = 5.0, tokens = min(10, 0 + 5*2.0) = 10; request 9 succeeds
    result = rl.request("d", 9, 5.0)
    assert result is True

    # 1 token left stored
    s = rl.get_stats("d")
    assert s["tokens"] == pytest.approx(1.0)
    assert s["last_update_time"] == pytest.approx(5.0)


# ── reset_bucket (interaction test) ──────────────────────────────────────────

def test_reset_bucket_restores_full():
    rl = make_rl(("e", 10, 1.0))
    rl.request("e", 8, 0.0)          # 2 tokens left
    rl.reset_bucket("e", 1.0)
    assert rl.get_tokens("e", 1.0) == pytest.approx(10.0)


def test_reset_sets_last_update_time():
    """After reset at t=5, refill should be calculated from t=5, not t=0."""
    rl = make_rl(("e", 10, 2.0))
    rl.request("e", 10, 0.0)         # drain; last_update_time=0
    rl.reset_bucket("e", 5.0)        # full again; last_update_time=5

    # At t=6: only 1 second of refill from t=5 → 10 + 2 = 12, capped at 10
    # But bucket is already full at reset, so still 10
    assert rl.get_tokens("e", 6.0) == pytest.approx(10.0)

    # Drain again, then check refill uses t=5 as baseline for the reset
    rl.request("e", 10, 5.0)         # drain at t=5; last_update_time=5
    # At t=7: 2 seconds * 2.0 = 4 tokens
    assert rl.get_tokens("e", 7.0) == pytest.approx(4.0)


# ── stats counting (interaction test) ─────────────────────────────────────────

def test_stats_counting():
    rl = make_rl(("f", 5, 1.0))
    rl.request("f", 3, 0.0)   # success
    rl.request("f", 3, 0.0)   # fail (only 2 left)
    rl.request("f", 2, 0.0)   # success
    rl.request("f", 1, 0.0)   # fail (0 left)
    s = rl.get_stats("f")
    assert s["total_requests"] == 4
    assert s["successful_requests"] == 2


def test_stats_tokens_not_projected():
    """get_stats returns stored tokens, not time-projected tokens."""
    rl = make_rl(("g", 10, 2.0))
    rl.request("g", 10, 0.0)   # drain; stored tokens = 0, last_update=0
    # Do NOT call request or reset — just check stats at a later logical time
    s = rl.get_stats("g")
    assert s["tokens"] == pytest.approx(0.0)
    assert s["last_update_time"] == pytest.approx(0.0)


# ── multi-step interaction test ───────────────────────────────────────────────

def test_sequential_requests_with_refill():
    """
    Full interaction: create → drain → partial refill → partial consume
    → refill again → check state.
    Each step depends on the previous step's stored state.
    """
    rl = make_rl(("h", 10, 1.0))

    # t=0: drain 7 tokens → 3 left
    assert rl.request("h", 7, 0.0) is True

    # t=2: refill 2 → 5 tokens; consume 4 → 1 left
    assert rl.request("h", 4, 2.0) is True

    # t=2: try to consume 2 → only 1 left → fail
    assert rl.request("h", 2, 2.0) is False

    # t=5: refill 3 (from t=2) → 4 tokens; consume 4 → 0 left
    assert rl.request("h", 4, 5.0) is True

    s = rl.get_stats("h")
    assert s["tokens"] == pytest.approx(0.0)
    assert s["last_update_time"] == pytest.approx(5.0)
    assert s["total_requests"] == 4
    assert s["successful_requests"] == 3


def test_two_buckets_independent():
    """Two buckets must not share state."""
    rl = RateLimiter()
    rl.create_bucket("p", 10, 1.0)
    rl.create_bucket("q", 5, 2.0)

    rl.request("p", 10, 0.0)  # drain p
    # q should be unaffected
    assert rl.get_tokens("q", 0.0) == pytest.approx(5.0)

    rl.request("q", 5, 0.0)   # drain q
    # p should still be drained
    assert rl.get_tokens("p", 0.0) == pytest.approx(0.0)

    # refill p at t=3: 3 tokens; refill q at t=1: 2 tokens
    assert rl.get_tokens("p", 3.0) == pytest.approx(3.0)
    assert rl.get_tokens("q", 1.0) == pytest.approx(2.0)
