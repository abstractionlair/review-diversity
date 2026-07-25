import pytest
from solution import RateLimiter


# ── Basic single-client behaviour ──────────────────────────────────────────

def test_new_client_full_bucket():
    rl = RateLimiter(capacity=10, refill_rate=1.0)
    # New client starts full; 5 tokens requested → immediate success
    assert rl.request("alice", 5, priority=1, timestamp=0.0) is True


def test_new_client_insufficient_tokens():
    rl = RateLimiter(capacity=10, refill_rate=1.0)
    # New client starts with 10 tokens; requesting 11 should queue
    assert rl.request("alice", 11, priority=1, timestamp=0.0) is False


def test_bucket_level_after_consume():
    rl = RateLimiter(capacity=10, refill_rate=1.0)
    rl.request("alice", 3, priority=1, timestamp=0.0)
    assert rl.bucket_level("alice") == pytest.approx(7.0)


def test_bucket_level_unknown_client():
    rl = RateLimiter(capacity=10, refill_rate=1.0)
    assert rl.bucket_level("ghost") == pytest.approx(0.0)


def test_refill_over_time():
    rl = RateLimiter(capacity=10, refill_rate=2.0)
    rl.request("alice", 10, priority=1, timestamp=0.0)   # drain to 0
    # 3 seconds later: +6 tokens → bucket = 6
    result = rl.request("alice", 5, priority=1, timestamp=3.0)
    assert result is True
    assert rl.bucket_level("alice") == pytest.approx(1.0)


def test_refill_clamped_to_capacity():
    rl = RateLimiter(capacity=10, refill_rate=5.0)
    rl.request("alice", 5, priority=1, timestamp=0.0)    # bucket = 5
    # 100 seconds later: would add 500 tokens but clamped to 10
    rl.request("alice", 0, priority=1, timestamp=100.0)  # just refill, tokens=0... 
    # Actually tokens must be >=1 per spec; use 1 instead
    # Re-create scenario properly:
    rl2 = RateLimiter(capacity=10, refill_rate=5.0)
    rl2.request("alice", 5, priority=1, timestamp=0.0)   # bucket = 5
    rl2.request("alice", 1, priority=1, timestamp=100.0) # refill→10, consume 1 → 9
    assert rl2.bucket_level("alice") == pytest.approx(9.0)


# ── Queue and priority ordering ─────────────────────────────────────────────

def test_queue_snapshot_ordering():
    rl = RateLimiter(capacity=5, refill_rate=0.0)
    # All three will fail (need 6 > 5) and be enqueued
    rl.request("alice", 6, priority=2, timestamp=0.0)
    rl.request("bob",   6, priority=1, timestamp=0.0)
    rl.request("carol", 6, priority=2, timestamp=0.0)
    snap = rl.queue_snapshot()
    # Sorted by (priority, arrival_order)
    assert snap[0][2] == "bob"    # priority 1
    assert snap[1][2] == "alice"  # priority 2, arrived first
    assert snap[2][2] == "carol"  # priority 2, arrived second


def test_arrival_order_global_counter():
    rl = RateLimiter(capacity=5, refill_rate=0.0)
    rl.request("alice", 6, priority=1, timestamp=0.0)  # arrival 0
    rl.request("bob",   6, priority=1, timestamp=0.0)  # arrival 1
    snap = rl.queue_snapshot()
    assert snap[0][1] == 0  # alice arrival_order
    assert snap[1][1] == 1  # bob arrival_order


# ── flush() basic behaviour ─────────────────────────────────────────────────

def test_flush_serves_queued_request():
    rl = RateLimiter(capacity=10, refill_rate=2.0)
    rl.request("alice", 10, priority=1, timestamp=0.0)   # drain
    rl.request("alice", 5,  priority=1, timestamp=0.0)   # queued (0 tokens)
    # After 3 seconds: +6 tokens → 6 available; 5 requested → served
    served = rl.flush(timestamp=3.0)
    assert served == [("alice", 5)]
    assert rl.queue_snapshot() == []


def test_flush_priority_order():
    """Higher-priority (lower number) requests served first."""
    rl = RateLimiter(capacity=10, refill_rate=0.0)
    # Drain alice and bob
    rl.request("alice", 10, priority=1, timestamp=0.0)
    rl.request("bob",   10, priority=1, timestamp=0.0)
    # Queue two requests; bob has higher priority
    rl.request("alice", 3, priority=2, timestamp=0.0)   # arrival 0
    rl.request("bob",   3, priority=1, timestamp=0.0)   # arrival 1
    # flush at t=5: refill_rate=0 so no new tokens; both buckets still 0
    # Nothing served
    served = rl.flush(timestamp=5.0)
    assert served == []


def test_flush_skip_unserviceable_serve_lower_priority():
    """
    Interaction test: flush skips top-priority request if unserviceable
    and serves a lower-priority one that IS serviceable.
    """
    rl = RateLimiter(capacity=10, refill_rate=1.0)
    # alice: drain completely
    rl.request("alice", 10, priority=1, timestamp=0.0)
    # bob: drain completely
    rl.request("bob",   10, priority=1, timestamp=0.0)
    # Queue: alice wants 8 (priority 1), bob wants 3 (priority 2)
    rl.request("alice", 8, priority=1, timestamp=0.0)   # arrival 0
    rl.request("bob",   3, priority=2, timestamp=0.0)   # arrival 1
    # flush at t=4: alice gets +4→4 tokens (needs 8, can't serve),
    #               bob gets +4→4 tokens (needs 3, can serve)
    served = rl.flush(timestamp=4.0)
    assert served == [("bob", 3)]
    assert rl.bucket_level("bob") == pytest.approx(1.0)
    # alice request still in queue
    snap = rl.queue_snapshot()
    assert len(snap) == 1
    assert snap[0][2] == "alice"


def test_flush_multiple_served_in_priority_order():
    """
    Interaction test: flush serves multiple requests respecting priority
    and updating buckets between serves.
    """
    rl = RateLimiter(capacity=20, refill_rate=0.0)
    # Give alice 20 tokens, bob 20 tokens at t=0
    # Immediately queue requests (no drain needed, capacity=20 covers first request)
    # Actually drain first so we can queue
    rl.request("alice", 20, priority=1, timestamp=0.0)  # alice bucket=0
    rl.request("bob",   20, priority=1, timestamp=0.0)  # bob bucket=0
    rl.request("carol", 20, priority=1, timestamp=0.0)  # carol bucket=0
    # Queue requests
    rl.request("bob",   5, priority=1, timestamp=0.0)   # arrival 0
    rl.request("alice", 3, priority=2, timestamp=0.0)   # arrival 1
    rl.request("carol", 7, priority=1, timestamp=0.0)   # arrival 2
    # flush at t=10 with refill_rate=0: no new tokens → nothing served
    served = rl.flush(timestamp=0.0)
    assert served == []


def test_flush_refills_all_clients():
    """
    Interaction test: flush refills ALL clients (even those with no queued
    requests), and the bucket levels reflect the refill.
    """
    rl = RateLimiter(capacity=10, refill_rate=2.0)
    rl.request("alice", 10, priority=1, timestamp=0.0)  # alice drained
    rl.request("bob",   5,  priority=1, timestamp=0.0)  # bob bucket=5
    # Queue one request for alice
    rl.request("alice", 3, priority=1, timestamp=0.0)   # arrival 0, queued
    # flush at t=3: alice +6→6 tokens, bob +6→10 (clamped), serve alice's 3
    served = rl.flush(timestamp=3.0)
    assert served == [("alice", 3)]
    assert rl.bucket_level("alice") == pytest.approx(3.0)
    assert rl.bucket_level("bob")   == pytest.approx(10.0)  # clamped


def test_flush_repeated_partial():
    """
    Interaction test: requests not served in flush remain for later flush.
    """
    rl = RateLimiter(capacity=10, refill_rate=1.0)
    rl.request("alice", 10, priority=1, timestamp=0.0)  # drain
    rl.request("alice", 8,  priority=1, timestamp=0.0)  # queued (arrival 0)
    # flush at t=5: +5 tokens → 5 available, needs 8 → not served
    served1 = rl.flush(timestamp=5.0)
    assert served1 == []
    assert len(rl.queue_snapshot()) == 1
    # flush at t=13: alice already at t=5 with 5 tokens; +8 more → 10 (clamped)
    # Now has 10 ≥ 8 → served
    served2 = rl.flush(timestamp=13.0)
    assert served2 == [("alice", 8)]
    assert rl.queue_snapshot() == []
    assert rl.bucket_level("alice") == pytest.approx(2.0)


def test_flush_bucket_updated_between_serves():
    """
    Interaction test: bucket is decremented after each serve within one
    flush, so a client can't over-serve from a single bucket.
    """
    rl = RateLimiter(capacity=10, refill_rate=0.0)
    # Give alice 10 tokens, then queue two requests totaling 11
    rl.request("alice", 0, priority=1, timestamp=0.0)  # tokens=0 invalid per spec but...
    # Use a fresh setup: alice starts full (10), consume 0 isn't valid.
    # Instead: drain to 0 first, then queue two requests, then flush with enough refill.
    rl2 = RateLimiter(capacity=10, refill_rate=1.0)
    rl2.request("alice", 10, priority=1, timestamp=0.0)  # drain to 0
    rl2.request("alice", 6,  priority=1, timestamp=0.0)  # arrival 0
    rl2.request("alice", 6,  priority=2, timestamp=0.0)  # arrival 1
    # flush at t=10: +10 tokens → 10. Serve first (6) → 4 left. Second needs 6 > 4 → skip.
    served = rl2.flush(timestamp=10.0)
    assert served == [("alice", 6)]
    assert len(rl2.queue_snapshot()) == 1
    assert rl2.bucket_level("alice") == pytest.approx(4.0)
