import pytest
from solution import RateLimiter


# ── Basic record behaviour ────────────────────────────────────────────────────

def test_record_within_limit():
    rl = RateLimiter(default_limit=3, window_seconds=10.0)
    assert rl.record("alice", 1.0) is True
    assert rl.record("alice", 2.0) is True
    assert rl.record("alice", 3.0) is True


def test_record_at_limit_returns_false():
    rl = RateLimiter(default_limit=3, window_seconds=10.0)
    rl.record("alice", 1.0)
    rl.record("alice", 2.0)
    rl.record("alice", 3.0)
    result = rl.record("alice", 4.0)
    assert result is False


def test_record_false_does_not_add_to_history():
    rl = RateLimiter(default_limit=3, window_seconds=10.0)
    rl.record("alice", 1.0)
    rl.record("alice", 2.0)
    rl.record("alice", 3.0)
    rl.record("alice", 4.0)  # False — must not be stored
    # At t=4.0 window covers (−6, 4], count should still be 3
    assert rl.get_count("alice", 4.0) == 3


def test_record_expiry_allows_new_request():
    rl = RateLimiter(default_limit=3, window_seconds=10.0)
    rl.record("alice", 1.0)
    rl.record("alice", 2.0)
    rl.record("alice", 3.0)
    # At t=11.0, timestamp 1.0 is exactly on the boundary → expired
    result = rl.record("alice", 11.0)
    assert result is True


# ── Basic get_count behaviour ─────────────────────────────────────────────────

def test_get_count_unknown_key():
    rl = RateLimiter(default_limit=5, window_seconds=60.0)
    assert rl.get_count("nobody", 100.0) == 0


def test_get_count_after_expiry():
    rl = RateLimiter(default_limit=3, window_seconds=10.0)
    rl.record("alice", 1.0)
    rl.record("alice", 5.0)
    rl.record("alice", 9.0)
    # At t=11.0: 1.0 is expired (1.0 == 11.0-10.0, not strictly greater)
    assert rl.get_count("alice", 11.0) == 2


def test_get_count_boundary_exact():
    """Timestamp exactly equal to (now - window) is expired, not counted."""
    rl = RateLimiter(default_limit=5, window_seconds=10.0)
    rl.record("x", 0.0)
    rl.record("x", 5.0)
    # At t=10.0: cutoff=0.0; t=0.0 is NOT strictly greater → expired
    assert rl.get_count("x", 10.0) == 1


# ── Basic top_overloaded behaviour ────────────────────────────────────────────

def test_top_overloaded_fewer_keys_than_n():
    rl = RateLimiter(default_limit=4, window_seconds=20.0)
    rl.record("a", 1.0)
    rl.record("b", 2.0)
    result = rl.top_overloaded(5.0, 10)
    assert len(result) == 2


def test_top_overloaded_excludes_expired_keys():
    rl = RateLimiter(default_limit=2, window_seconds=5.0)
    rl.record("old", 1.0)
    rl.record("new", 8.0)
    # At t=10.0: "old" has t=1.0, cutoff=5.0 → expired; "new" has t=8.0 → valid
    result = rl.top_overloaded(10.0, 5)
    keys = [k for k, _ in result]
    assert "old" not in keys
    assert "new" in keys


# ── Interaction tests (require multiple methods to be correct together) ───────

def test_interaction_record_then_top_overloaded_fractions():
    """Fractions in top_overloaded must reflect the actual sliding-window count."""
    rl = RateLimiter(default_limit=4, window_seconds=10.0)
    rl.record("alice", 1.0)
    rl.record("alice", 2.0)
    rl.record("alice", 3.0)   # alice: 3 valid
    rl.record("bob", 5.0)
    rl.record("bob", 6.0)     # bob: 2 valid
    result = rl.top_overloaded(8.0, 2)
    assert result[0] == ("alice", 3 / 4)
    assert result[1] == ("bob", 2 / 4)


def test_interaction_expiry_affects_top_overloaded_ordering():
    """After some entries expire, ordering in top_overloaded must update."""
    rl = RateLimiter(default_limit=4, window_seconds=10.0)
    # alice gets 3 early requests
    rl.record("alice", 1.0)
    rl.record("alice", 2.0)
    rl.record("alice", 3.0)
    # bob gets 2 later requests
    rl.record("bob", 8.0)
    rl.record("bob", 9.0)
    # At t=12.0: alice's timestamps 1,2,3 all expire (cutoff=2.0: 1.0 and 2.0 expire, 3.0 expires too)
    # cutoff = 12.0 - 10.0 = 2.0; keep t > 2.0
    # alice: only t=3.0 remains → count=1, fraction=1/4
    # bob: t=8.0 and t=9.0 remain → count=2, fraction=2/4
    result = rl.top_overloaded(12.0, 2)
    assert result[0][0] == "bob"
    assert result[1][0] == "alice"


def test_interaction_tiebreak_lexicographic():
    """Keys with identical fractions must be sorted lexicographically ascending."""
    rl = RateLimiter(default_limit=4, window_seconds=20.0)
    for key in ["charlie", "alice", "bob"]:
        rl.record(key, 1.0)
        rl.record(key, 2.0)  # each has count=2, fraction=0.5
    result = rl.top_overloaded(5.0, 3)
    keys = [k for k, _ in result]
    assert keys == ["alice", "bob", "charlie"]
    for _, frac in result:
        assert frac == 2 / 4


def test_interaction_top_overloaded_purges_shared_state():
    """top_overloaded purging must be visible to subsequent get_count calls."""
    rl = RateLimiter(default_limit=3, window_seconds=5.0)
    rl.record("x", 1.0)
    rl.record("x", 2.0)
    # At t=7.0: cutoff=2.0; t=1.0 expires, t=2.0 is on boundary → also expires
    rl.top_overloaded(7.0, 5)
    # After top_overloaded purged x's history, get_count should see 0
    assert rl.get_count("x", 7.0) == 0


def test_interaction_record_after_top_overloaded_purge():
    """After top_overloaded purges expired entries, record should allow new requests."""
    rl = RateLimiter(default_limit=2, window_seconds=5.0)
    rl.record("y", 1.0)
    rl.record("y", 2.0)  # now at limit
    # At t=8.0: both expire (cutoff=3.0; 1.0 and 2.0 not > 3.0)
    rl.top_overloaded(8.0, 5)
    # Now history is purged; record at t=8.0 should succeed
    assert rl.record("y", 8.0) is True


def test_interaction_mixed_keys_get_count_and_top():
    """get_count and top_overloaded must share the same purged state."""
    rl = RateLimiter(default_limit=3, window_seconds=10.0)
    rl.record("p", 1.0)
    rl.record("p", 5.0)
    rl.record("q", 3.0)
    rl.record("q", 6.0)
    rl.record("q", 7.0)
    # At t=12.0: cutoff=2.0
    # p: t=1.0 expires (1.0 not > 2.0), t=5.0 stays → count=1
    # q: t=3.0 stays (3.0 > 2.0), t=6.0, t=7.0 → count=3
    count_p = rl.get_count("p", 12.0)
    count_q = rl.get_count("q", 12.0)
    assert count_p == 1
    assert count_q == 3
    top = rl.top_overloaded(12.0, 2)
    assert top[0] == ("q", 3 / 3)
    assert top[1] == ("p", 1 / 3)


def test_interaction_record_limit_then_expiry_then_record():
    """Full cycle: hit limit, wait for expiry, record again, verify count."""
    rl = RateLimiter(default_limit=2, window_seconds=10.0)
    assert rl.record("z", 1.0) is True
    assert rl.record("z", 2.0) is True
    assert rl.record("z", 5.0) is False   # at limit
    # At t=12.0: cutoff=2.0; t=1.0 expires, t=2.0 is on boundary → expires
    assert rl.record("z", 12.0) is True   # one slot free
    assert rl.get_count("z", 12.0) == 1   # only t=12.0 is in window
