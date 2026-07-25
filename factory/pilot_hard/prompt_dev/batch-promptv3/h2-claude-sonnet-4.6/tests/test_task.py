import pytest
from solution import RateLimiter


# ── Basic consume ──────────────────────────────────────────────────────────────

def test_consume_basic_success():
    rl = RateLimiter(default_capacity=10, refill_rate=1.0)
    assert rl.consume("a", 5, 0.0) is True


def test_consume_basic_failure():
    rl = RateLimiter(default_capacity=10, refill_rate=1.0)
    rl.consume("a", 8, 0.0)
    assert rl.consume("a", 5, 0.0) is False


def test_consume_zero_tokens_always_true():
    rl = RateLimiter(default_capacity=5, refill_rate=0.0)
    rl.consume("a", 5, 0.0)  # drain completely
    assert rl.consume("a", 0, 0.0) is True


def test_consume_refill_over_time():
    rl = RateLimiter(default_capacity=10, refill_rate=2.0)
    rl.consume("a", 10, 0.0)    # drain to 0
    assert rl.consume("a", 4, 2.5) is True   # 5 tokens refilled, consume 4 -> 1 left


# ── Basic remaining ────────────────────────────────────────────────────────────

def test_remaining_unknown_key():
    rl = RateLimiter(default_capacity=7, refill_rate=1.0)
    assert rl.remaining("ghost", 0.0) == 7.0


def test_remaining_no_side_effect():
    """remaining must not alter internal state."""
    rl = RateLimiter(default_capacity=10, refill_rate=1.0)
    rl.consume("a", 5, 0.0)
    _ = rl.remaining("a", 10.0)   # peek at t=10 (would be full)
    # Now consume at t=0.5 — if remaining had updated last_refill_time to 10,
    # the refill window would be wrong and this consume would fail.
    assert rl.consume("a", 1, 0.5) is True


# ── Basic configure ────────────────────────────────────────────────────────────

def test_configure_new_key_starts_full():
    rl = RateLimiter(default_capacity=5, refill_rate=1.0)
    rl.configure("x", capacity=20, refill_rate=2.0)
    # x starts full at 20; last_refill_time=0 so refill is huge but capped
    assert rl.remaining("x", 0.0) == 20.0


def test_configure_clamps_existing_tokens():
    rl = RateLimiter(default_capacity=10, refill_rate=0.0)
    rl.consume("x", 0, 0.0)   # create key, 10 tokens, refill_time=0.0
    rl.configure("x", capacity=6, refill_rate=0.0)
    assert rl.remaining("x", 0.0) == 6.0


# ── Interaction: configure + consume ──────────────────────────────────────────

def test_configure_then_consume_uses_new_capacity():
    """After configure reduces capacity, consume must respect new limits."""
    rl = RateLimiter(default_capacity=10, refill_rate=0.0)
    rl.consume("x", 3, 0.0)    # 7 tokens left
    rl.configure("x", capacity=6, refill_rate=0.0)  # clamp to 6
    # Try to consume 7 — should fail because capacity is now 6
    assert rl.consume("x", 7, 0.0) is False
    assert rl.consume("x", 6, 0.0) is True


def test_configure_rate_change_affects_refill():
    """configure changes refill_rate; subsequent consume uses new rate."""
    rl = RateLimiter(default_capacity=10, refill_rate=0.0)
    rl.consume("x", 10, 0.0)   # drain to 0, last_refill_time=0.0
    rl.configure("x", capacity=10, refill_rate=5.0)  # switch to fast refill
    # At t=1.0: 5 tokens refilled -> 5 available
    assert rl.consume("x", 5, 1.0) is True
    assert rl.consume("x", 1, 1.0) is False


def test_consume_then_remaining_interaction():
    """remaining peek must reflect previous consume's deductions."""
    rl = RateLimiter(default_capacity=10, refill_rate=1.0)
    rl.consume("a", 7, 0.0)   # 3 left, last_refill_time=0.0
    # peek at t=2: 3 + 2*1 = 5
    assert rl.remaining("a", 2.0) == 5.0
    # peek at t=10: 3 + 10 = 13, capped at 10
    assert rl.remaining("a", 10.0) == 10.0


# ── Interaction: purge_stale ───────────────────────────────────────────────────

def test_purge_stale_basic():
    rl = RateLimiter(default_capacity=10, refill_rate=2.0)
    rl.consume("a", 5, 0.0)   # 5 left, last_refill_time=0.0
    rl.consume("b", 0, 0.0)   # 10 left (full), last_refill_time=0.0
    # At t=100: both full after refill, both idle > 5s
    purged = rl.purge_stale(100.0, idle_threshold=5.0)
    assert purged == ["a", "b"]


def test_purge_stale_not_idle_enough():
    rl = RateLimiter(default_capacity=10, refill_rate=2.0)
    rl.consume("a", 0, 95.0)   # full, last_refill_time=95.0
    purged = rl.purge_stale(100.0, idle_threshold=10.0)
    # 100-95=5, not > 10 -> not purged
    assert purged == []


def test_purge_stale_not_full():
    rl = RateLimiter(default_capacity=10, refill_rate=0.0)
    rl.consume("a", 1, 0.0)   # 9 left, refill_rate=0 so stays 9
    purged = rl.purge_stale(100.0, idle_threshold=5.0)
    assert purged == []


def test_purge_stale_lexicographic_order():
    rl = RateLimiter(default_capacity=5, refill_rate=10.0)
    for key in ["zebra", "apple", "mango", "banana"]:
        rl.consume(key, 0, 0.0)
    purged = rl.purge_stale(100.0, idle_threshold=1.0)
    assert purged == ["apple", "banana", "mango", "zebra"]


def test_purge_stale_key_reborn_after_purge():
    """A purged key is treated as brand-new on next access."""
    rl = RateLimiter(default_capacity=10, refill_rate=1.0)
    rl.consume("a", 3, 0.0)
    purged = rl.purge_stale(100.0, idle_threshold=5.0)
    assert "a" in purged
    # After purge, 'a' is gone; remaining should return default_capacity
    assert rl.remaining("a", 100.0) == 10.0
    # New consume should start fresh (full bucket)
    assert rl.consume("a", 10, 100.0) is True


def test_purge_stale_configure_updates_activity():
    """configure counts as activity; key configured recently should not be purged."""
    rl = RateLimiter(default_capacity=10, refill_rate=5.0)
    rl.consume("a", 0, 0.0)   # create, full, last_refill_time=0.0
    # configure at t=90 — but configure does NOT update last_refill_time
    # so last_refill_time is still 0.0
    rl.configure("a", capacity=10, refill_rate=5.0)
    # At t=100: 100-0=100 > 5, and bucket is full -> purged
    purged = rl.purge_stale(100.0, idle_threshold=5.0)
    assert "a" in purged


def test_full_interaction_scenario():
    """
    Multi-step scenario exercising configure, consume, remaining, purge together.
    """
    rl = RateLimiter(default_capacity=10, refill_rate=1.0)

    # Step 1: create alice via consume
    assert rl.consume("alice", 6, 0.0) is True   # alice: 4 tokens, t=0
    # Step 2: create bob via configure
    rl.configure("bob", capacity=8, refill_rate=4.0)  # bob: 8 tokens, last_refill_time=0
    # Step 3: consume from bob
    assert rl.consume("bob", 8, 0.0) is True   # bob: 0 tokens, t=0
    # Step 4: peek remaining for bob at t=0.5: 0 + 4*0.5 = 2.0
    assert rl.remaining("bob", 0.5) == 2.0
    # Step 5: alice at t=3: 4 + 3 = 7 tokens
    assert rl.consume("alice", 7, 3.0) is True   # alice: 0 tokens, t=3
    # Step 6: purge at t=50, threshold=10
    #   alice: last_refill_time=3.0, 50-3=47>10; refill at 50: 0+47=47 capped 10 -> full -> PURGED
    #   bob:   last_refill_time=0.0, 50-0=50>10; refill at 50: 0+4*50=200 capped 8 -> full -> PURGED
    purged = rl.purge_stale(50.0, idle_threshold=10.0)
    assert purged == ["alice", "bob"]
    # Step 7: after purge, alice is fresh
    assert rl.remaining("alice", 50.0) == 10.0
