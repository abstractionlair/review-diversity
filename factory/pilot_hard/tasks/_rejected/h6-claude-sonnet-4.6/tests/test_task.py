import pytest
from solution import Leaderboard


# ── basic record + top ────────────────────────────────────────────────────────

def test_top_basic():
    lb = Leaderboard()
    lb.record("alice", 100, 1)
    lb.record("bob", 200, 2)
    lb.record("carol", 150, 3)
    result = lb.top(3, 1, 3)
    assert result == [("bob", 200), ("carol", 150), ("alice", 100)]


def test_top_n_less_than_players():
    lb = Leaderboard()
    lb.record("alice", 100, 1)
    lb.record("bob", 200, 2)
    lb.record("carol", 150, 3)
    result = lb.top(2, 1, 3)
    assert result == [("bob", 200), ("carol", 150)]


def test_top_empty_window():
    lb = Leaderboard()
    lb.record("alice", 100, 1)
    lb.record("bob", 200, 5)
    result = lb.top(3, 2, 4)
    assert result == []


def test_top_n_zero():
    lb = Leaderboard()
    lb.record("alice", 100, 1)
    result = lb.top(0, 1, 10)
    assert result == []


def test_top_tie_breaking():
    lb = Leaderboard()
    lb.record("charlie", 100, 1)
    lb.record("alice", 100, 2)
    lb.record("bob", 100, 3)
    result = lb.top(3, 1, 3)
    assert result == [("alice", 100), ("bob", 100), ("charlie", 100)]


# ── basic delta ───────────────────────────────────────────────────────────────

def test_delta_basic():
    lb = Leaderboard()
    lb.record("alice", 50, 1)
    lb.record("alice", 80, 5)
    assert lb.delta("alice", 1, 5) == 30


def test_delta_no_record_before_t1():
    lb = Leaderboard()
    lb.record("alice", 70, 5)
    # no record at or before t1=2, so score@2 = 0
    assert lb.delta("alice", 2, 5) == 70


def test_delta_unknown_player():
    lb = Leaderboard()
    with pytest.raises(KeyError):
        lb.delta("ghost", 1, 10)


def test_delta_no_record_before_t2():
    lb = Leaderboard()
    lb.record("alice", 70, 3)
    # no record at or before t2=2 (t2 < first record), score@2 = 0
    # score@1 also 0 (no record at or before 1)
    assert lb.delta("alice", 1, 2) == 0


# ── overwrite same timestamp ──────────────────────────────────────────────────

def test_overwrite_same_timestamp():
    lb = Leaderboard()
    lb.record("alice", 50, 3)
    lb.record("alice", 90, 3)  # overwrites
    result = lb.top(1, 1, 5)
    assert result == [("alice", 90)]


# ── rollback interactions ─────────────────────────────────────────────────────

def test_rollback_removes_records():
    lb = Leaderboard()
    lb.record("alice", 100, 1)
    lb.record("alice", 200, 5)
    lb.record("bob", 150, 3)
    lb.rollback(2)
    # only timestamp<=2 survive: alice@1=100, bob@3 is gone
    result = lb.top(3, 1, 10)
    assert result == [("alice", 100)]


def test_rollback_then_record():
    lb = Leaderboard()
    lb.record("alice", 100, 1)
    lb.record("alice", 200, 5)
    lb.rollback(2)
    lb.record("alice", 300, 4)  # new record after rollback
    result = lb.top(1, 1, 10)
    assert result == [("alice", 300)]


def test_rollback_then_delta():
    lb = Leaderboard()
    lb.record("alice", 50, 1)
    lb.record("alice", 120, 7)
    lb.rollback(3)
    # alice@7 removed; only alice@1=50 remains
    assert lb.delta("alice", 1, 10) == 0  # score@1=50, score@10=50 (latest<=10 is ts=1), delta=0


def test_rollback_removes_player_entirely():
    lb = Leaderboard()
    lb.record("alice", 100, 5)
    lb.rollback(2)
    with pytest.raises(KeyError):
        lb.delta("alice", 1, 10)


# ── interaction tests (multi-method correctness) ──────────────────────────────

def test_interaction_top_uses_latest_in_window():
    """top() must pick the latest record within [since,until], not just any."""
    lb = Leaderboard()
    lb.record("alice", 10, 1)
    lb.record("alice", 50, 3)
    lb.record("alice", 20, 5)
    lb.record("bob", 40, 4)
    # window [2,4]: alice's records in window: ts=3(50), ts=5 excluded (>4)
    # so alice effective=50, bob effective=40
    result = lb.top(2, 2, 4)
    assert result == [("alice", 50), ("bob", 40)]


def test_interaction_overwrite_affects_delta():
    """Overwrite at same timestamp must affect delta computation."""
    lb = Leaderboard()
    lb.record("alice", 50, 3)
    lb.record("alice", 90, 3)  # overwrites ts=3 to 90
    lb.record("alice", 110, 7)
    # score@3 = 90 (overwritten), score@7 = 110
    assert lb.delta("alice", 3, 7) == 20


def test_interaction_rollback_top_delta():
    """After rollback, both top() and delta() must reflect the pruned state."""
    lb = Leaderboard()
    lb.record("alice", 30, 1)
    lb.record("alice", 80, 4)
    lb.record("bob", 60, 2)
    lb.record("bob", 90, 6)
    lb.rollback(3)
    # Survivors: alice@1=30, bob@2=60
    top_result = lb.top(2, 1, 10)
    assert top_result == [("bob", 60), ("alice", 30)]
    # delta for alice: score@1=30, score@10=30 (latest<=10 is ts=1)
    assert lb.delta("alice", 1, 10) == 0
    # delta for bob: score@1=0 (no record<=1 for bob... wait bob@2 exists)
    # score@1: latest bob record <= 1: none -> 0
    # score@10: latest bob record <= 10: ts=2 -> 60
    assert lb.delta("bob", 1, 10) == 60


def test_interaction_multiple_players_window_tie():
    """top() tie-breaking + window filtering must work together correctly."""
    lb = Leaderboard()
    lb.record("zara", 200, 1)
    lb.record("zara", 100, 3)   # zara's latest in [2,4] is ts=3: score=100
    lb.record("anna", 100, 2)   # anna's latest in [2,4] is ts=2: score=100
    lb.record("mike", 100, 4)   # mike's latest in [2,4] is ts=4: score=100
    lb.record("anna", 50, 5)    # outside window [2,4]
    result = lb.top(3, 2, 4)
    # all three have score 100, tie-break by name ascending: anna, mike, zara
    assert result == [("anna", 100), ("mike", 100), ("zara", 100)]
