import pytest
from solution import RateLimiter


# ── helpers ──────────────────────────────────────────────────────────────────

def make_rl(ws=10, wm=3, bc=5, rr=1.0):
    return RateLimiter(window_seconds=ws, window_max_requests=wm,
                       bucket_capacity=bc, refill_rate=rr)


# ── basic allow / deny ────────────────────────────────────────────────────────

def test_new_client_first_request_allowed():
    rl = make_rl()
    assert rl.allow_request("alice", 100.0) is True


def test_window_limit_blocks_excess():
    rl = make_rl(ws=10, wm=3, bc=10, rr=2.0)
    assert rl.allow_request("alice", 100.0) is True
    assert rl.allow_request("alice", 100.0) is True
    assert rl.allow_request("alice", 100.0) is True
    # window now has 3 requests; 4th must be denied
    assert rl.allow_request("alice", 100.0) is False


def test_bucket_empty_blocks_request():
    # bucket_capacity=2, refill_rate=0 → bucket empties after 2 requests, never refills
    rl = make_rl(ws=100, wm=50, bc=2, rr=0.0)
    assert rl.allow_request("bob", 1.0) is True
    assert rl.allow_request("bob", 1.0) is True
    assert rl.allow_request("bob", 1.0) is False


def test_denied_request_does_not_consume_token():
    # window blocks the request; bucket should be unchanged
    rl = make_rl(ws=10, wm=1, bc=5, rr=0.0)
    assert rl.allow_request("alice", 100.0) is True   # window=1, bucket=4
    assert rl.allow_request("alice", 100.0) is False  # window full → denied
    # token count should still be 4 (not 3)
    assert rl.get_bucket_tokens("alice", 100.0) == pytest.approx(4.0)


def test_denied_request_does_not_record_timestamp():
    rl = make_rl(ws=10, wm=2, bc=5, rr=0.0)
    assert rl.allow_request("alice", 100.0) is True
    assert rl.allow_request("alice", 100.0) is True
    assert rl.allow_request("alice", 100.0) is False  # denied
    # window count should be 2, not 3
    assert rl.get_window_count("alice", 100.0) == 2


# ── sliding window edge cases ─────────────────────────────────────────────────

def test_sliding_window_expires_old_requests():
    rl = make_rl(ws=10, wm=3, bc=100, rr=0.0)
    rl.allow_request("alice", 100.0)
    rl.allow_request("alice", 101.0)
    rl.allow_request("alice", 102.0)
    # at t=112, all three are outside (102, 112] — window=(102,112]
    # t=100 ≤ 102 → outside; t=101 ≤ 102 → outside; t=102 ≤ 102 → outside (strict)
    assert rl.allow_request("alice", 112.0) is True


def test_sliding_window_boundary_strict():
    """Timestamp exactly at current_time - window_seconds is NOT in window."""
    rl = make_rl(ws=10, wm=1, bc=100, rr=0.0)
    rl.allow_request("alice", 100.0)   # recorded at t=100
    # at t=110, window is (100, 110]; t=100 is NOT included → count=0
    assert rl.allow_request("alice", 110.0) is True


def test_sliding_window_boundary_inside():
    """Timestamp at current_time - window_seconds + epsilon IS in window."""
    rl = make_rl(ws=10, wm=1, bc=100, rr=0.0)
    rl.allow_request("alice", 100.1)   # recorded at t=100.1
    # at t=110, window is (100, 110]; t=100.1 IS included → count=1
    assert rl.allow_request("alice", 110.0) is False


# ── token bucket edge cases ───────────────────────────────────────────────────

def test_bucket_refill_caps_at_capacity():
    rl = make_rl(ws=100, wm=50, bc=5, rr=10.0)
    rl.allow_request("alice", 100.0)   # bucket: 5-1=4, stored at t=100
    # 10 seconds later: refill = 10*10=100 tokens, capped at 5 → bucket=5
    assert rl.get_bucket_tokens("alice", 110.0) == pytest.approx(5.0)


def test_bucket_refill_fractional():
    rl = make_rl(ws=100, wm=50, bc=10, rr=1.0)
    rl.allow_request("alice", 100.0)   # bucket: 10-1=9, stored at t=100
    # 0.5 seconds later: refill = 0.5 → bucket = 9.5
    assert rl.get_bucket_tokens("alice", 100.5) == pytest.approx(9.5)


def test_bucket_refill_applied_before_allow_check():
    """Bucket refill happens before the allow check, enabling a previously-empty bucket."""
    rl = make_rl(ws=100, wm=50, bc=2, rr=1.0)
    rl.allow_request("alice", 100.0)   # bucket: 2-1=1
    rl.allow_request("alice", 100.0)   # bucket: 1-1=0
    # bucket is now 0; after 1.0s refill → 1 token → allow
    assert rl.allow_request("alice", 101.0) is True


def test_get_bucket_tokens_unknown_client_returns_capacity():
    rl = make_rl(ws=10, wm=3, bc=7, rr=1.0)
    assert rl.get_bucket_tokens("unknown", 100.0) == pytest.approx(7.0)


def test_get_window_count_unknown_client_returns_zero():
    rl = make_rl()
    assert rl.get_window_count("nobody", 100.0) == 0


# ── interaction tests ─────────────────────────────────────────────────────────

def test_interaction_window_and_bucket_both_required():
    """Both window and bucket must pass; failing one blocks even if the other is fine."""
    rl = make_rl(ws=10, wm=2, bc=3, rr=0.0)
    # Use up the window
    rl.allow_request("alice", 100.0)  # w=1, b=2
    rl.allow_request("alice", 100.0)  # w=2, b=1
    # Window full: next request denied even though bucket has 1 token
    assert rl.allow_request("alice", 100.0) is False
    # Bucket should still be 1.0 (not consumed on denial)
    assert rl.get_bucket_tokens("alice", 100.0) == pytest.approx(1.0)
    # Use up the bucket on a different client to confirm it works independently
    rl2 = make_rl(ws=10, wm=50, bc=1, rr=0.0)
    rl2.allow_request("bob", 100.0)   # b=0
    # Bucket empty: denied even though window has room
    assert rl2.allow_request("bob", 100.0) is False
    assert rl2.get_window_count("bob", 100.0) == 1  # only 1 recorded


def test_interaction_refill_enables_request_after_window_expires():
    """A request is only possible once BOTH the window has room AND the bucket is refilled."""
    rl = make_rl(ws=5, wm=2, bc=2, rr=0.5)
    rl.allow_request("alice", 100.0)  # w=1, b=1
    rl.allow_request("alice", 100.0)  # w=2, b=0
    # At t=104: window (99,104] still contains both t=100 requests → window full
    # bucket: 0 + 4*0.5=2.0 tokens available
    assert rl.allow_request("alice", 104.0) is False
    # At t=105: window (100,105] — t=100 is NOT included (strict) → window count=0
    # bucket: 0 + 5*0.5=2.5 → capped at 2.0
    assert rl.allow_request("alice", 105.0) is True
    # After that: w=1, b=1
    assert rl.get_window_count("alice", 105.0) == 1
    assert rl.get_bucket_tokens("alice", 105.0) == pytest.approx(1.0)


def test_interaction_reset_restores_both_window_and_bucket():
    """reset_client clears both the window log and bucket; client starts fresh."""
    rl = make_rl(ws=10, wm=2, bc=3, rr=0.0)
    rl.allow_request("alice", 100.0)  # w=1, b=2
    rl.allow_request("alice", 100.0)  # w=2, b=1
    # Window full, bucket partially depleted
    assert rl.allow_request("alice", 100.0) is False
    rl.reset_client("alice")
    # After reset: fresh state → full bucket, empty window
    assert rl.get_window_count("alice", 100.0) == 0
    assert rl.get_bucket_tokens("alice", 100.0) == pytest.approx(3.0)
    assert rl.allow_request("alice", 100.0) is True


def test_interaction_multiple_clients_independent():
    """State changes for one client do not affect another."""
    rl = make_rl(ws=10, wm=2, bc=3, rr=1.0)
    rl.allow_request("alice", 100.0)
    rl.allow_request("alice", 100.0)
    # alice window full, but bob is untouched
    assert rl.allow_request("bob", 100.0) is True
    assert rl.get_window_count("alice", 100.0) == 2
    assert rl.get_window_count("bob", 100.0) == 1
    assert rl.get_bucket_tokens("alice", 100.0) == pytest.approx(1.0)
    assert rl.get_bucket_tokens("bob", 100.0) == pytest.approx(2.0)


def test_interaction_get_methods_do_not_mutate_state():
    """Calling get_window_count and get_bucket_tokens must not affect subsequent allow_request."""
    rl = make_rl(ws=10, wm=3, bc=5, rr=1.0)
    rl.allow_request("alice", 100.0)   # w=1, b=4, stored_time=100
    # Call getters at t=102 — should NOT store refilled tokens or trim window
    _ = rl.get_window_count("alice", 102.0)
    _ = rl.get_bucket_tokens("alice", 102.0)
    # Now allow at t=102: refill from t=100 → +2 tokens → min(4+2,5)=5, -1=4
    result = rl.allow_request("alice", 102.0)
    assert result is True
    assert rl.get_bucket_tokens("alice", 102.0) == pytest.approx(4.0)
    assert rl.get_window_count("alice", 102.0) == 2
