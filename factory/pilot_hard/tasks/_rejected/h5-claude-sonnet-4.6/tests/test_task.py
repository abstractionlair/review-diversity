import pytest
from solution import Leaderboard


# ── basic single-player behaviour ────────────────────────────────────────────

def test_single_player_score():
    lb = Leaderboard(window=10)
    lb.record("alice", 20, timestamp=5)
    assert lb.player_score("alice", timestamp=10) == 20


def test_additive_scores_same_player():
    lb = Leaderboard(window=10)
    lb.record("alice", 10, timestamp=3)
    lb.record("alice", 20, timestamp=7)
    assert lb.player_score("alice", timestamp=10) == 30


def test_out_of_window_entry_excluded():
    lb = Leaderboard(window=10)
    lb.record("alice", 50, timestamp=1)
    lb.record("alice", 5, timestamp=15)
    # at timestamp=15, window=[5,15]; entry at t=1 excluded
    assert lb.player_score("alice", timestamp=15) == 5


def test_window_boundary_inclusive():
    lb = Leaderboard(window=10)
    lb.record("alice", 7, timestamp=5)
    lb.record("alice", 3, timestamp=15)
    # at timestamp=15, window=[5,15]; t=5 is exactly on boundary → included
    assert lb.player_score("alice", timestamp=15) == 10


def test_nonexistent_player_score_zero():
    lb = Leaderboard(window=10)
    assert lb.player_score("ghost", timestamp=100) == 0


# ── remove_player ─────────────────────────────────────────────────────────────

def test_remove_player_clears_history():
    lb = Leaderboard(window=10)
    lb.record("alice", 100, timestamp=5)
    lb.remove_player("alice")
    assert lb.player_score("alice", timestamp=10) == 0


def test_remove_nonexistent_is_noop():
    lb = Leaderboard(window=10)
    lb.remove_player("ghost")  # must not raise


def test_remove_then_rerecord():
    lb = Leaderboard(window=10)
    lb.record("alice", 100, timestamp=1)
    lb.remove_player("alice")
    lb.record("alice", 25, timestamp=20)
    assert lb.player_score("alice", timestamp=25) == 25


# ── top() basic ───────────────────────────────────────────────────────────────

def test_top_basic_ordering():
    lb = Leaderboard(window=10)
    lb.record("alice", 30, timestamp=5)
    lb.record("bob", 50, timestamp=5)
    lb.record("carol", 20, timestamp=5)
    result = lb.top(3, timestamp=10)
    assert result == ["bob", "alice", "carol"]


def test_top_k_larger_than_players():
    lb = Leaderboard(window=10)
    lb.record("alice", 10, timestamp=5)
    lb.record("bob", 20, timestamp=5)
    result = lb.top(10, timestamp=10)
    assert len(result) == 2
    assert result[0] == "bob"


def test_top_excludes_out_of_window_players():
    lb = Leaderboard(window=10)
    lb.record("alice", 100, timestamp=1)
    lb.record("bob", 5, timestamp=15)
    # at timestamp=15, window=[5,15]; alice's entry at t=1 is out of window
    result = lb.top(5, timestamp=15)
    assert result == ["bob"]


# ── interaction tests (depend on MULTIPLE interacting behaviours) ─────────────

def test_interaction_tiebreak_by_recent_timestamp():
    """
    Two players with equal windowed scores; the one whose most-recent
    in-window entry has the EARLIER timestamp wins.
    Requires: correct windowed aggregation AND correct tie-breaking logic.
    """
    lb = Leaderboard(window=20)
    lb.record("alice", 40, timestamp=5)   # most-recent in-window ts=5
    lb.record("bob",   40, timestamp=10)  # most-recent in-window ts=10
    # alice's most-recent in-window ts (5) < bob's (10) → alice ranks first
    result = lb.top(2, timestamp=20)
    assert result == ["alice", "bob"]


def test_interaction_tiebreak_alphabetical():
    """
    Equal windowed scores AND equal most-recent in-window timestamps →
    alphabetical tiebreak.
    Requires: windowed aggregation + timestamp tie-break + name tie-break.
    """
    lb = Leaderboard(window=10)
    lb.record("zara", 50, timestamp=5)
    lb.record("alice", 50, timestamp=5)
    lb.record("mike", 50, timestamp=5)
    result = lb.top(3, timestamp=10)
    assert result == ["alice", "mike", "zara"]


def test_interaction_partial_window_changes_ranking():
    """
    As the query timestamp advances, older entries fall out of the window,
    changing both scores AND tie-break timestamps, altering the ranking.
    Requires: correct window filtering interacting with aggregation and
    tie-breaking.
    """
    lb = Leaderboard(window=10)
    lb.record("alice", 10, timestamp=1)
    lb.record("alice", 30, timestamp=8)   # alice total at t=15: only t=8 in [5,15] → 30
    lb.record("bob",   20, timestamp=5)   # bob total at t=15: t=5 in [5,15] → 20
    lb.record("bob",   15, timestamp=9)   # bob total at t=15: t=9 in [5,15] → 35

    # at timestamp=15, window=[5,15]
    # alice: entry t=1 excluded, t=8 included → score=30, most-recent=8
    # bob:   entry t=5 included, t=9 included → score=35, most-recent=9
    result = lb.top(2, timestamp=15)
    assert result == ["bob", "alice"]


def test_interaction_remove_affects_top():
    """
    remove_player() must interact correctly with top(): removed player
    must not appear even if they had the highest score.
    Requires: remove_player state interacting with top() aggregation.
    """
    lb = Leaderboard(window=10)
    lb.record("alice", 100, timestamp=5)
    lb.record("bob",   50, timestamp=5)
    lb.record("carol", 30, timestamp=5)
    lb.remove_player("alice")
    result = lb.top(3, timestamp=10)
    assert result == ["bob", "carol"]
    assert "alice" not in result


def test_interaction_mixed_window_tiebreak_complex():
    """
    Complex scenario: after window shift, one player loses some entries
    (lowering their score), creating a new tie that must be broken by
    most-recent in-window timestamp, then alphabetically.
    Requires: all four behaviours interacting.
    """
    lb = Leaderboard(window=10)
    # At timestamp=20, window=[10,20]
    lb.record("alice", 20, timestamp=10)  # in window at t=20
    lb.record("alice", 20, timestamp=5)   # out of window at t=20
    lb.record("bob",   40, timestamp=12)  # in window at t=20
    lb.record("carol", 40, timestamp=15)  # in window at t=20

    # alice: only t=10 in window → score=20
    # bob:   t=12 in window → score=40, most-recent=12
    # carol: t=15 in window → score=40, most-recent=15
    # bob and carol tied at 40; bob's most-recent (12) < carol's (15) → bob first
    result = lb.top(3, timestamp=20)
    assert result == ["bob", "carol", "alice"]


def test_interaction_rerecord_after_remove_ranking():
    """
    After removing a player and re-recording, they should re-enter rankings
    based solely on new entries — old entries must not affect tie-breaking.
    Requires: remove_player interacting with record and top.
    """
    lb = Leaderboard(window=10)
    lb.record("alice", 100, timestamp=1)   # will be removed
    lb.record("bob",   50, timestamp=5)
    lb.remove_player("alice")
    lb.record("alice", 50, timestamp=8)    # alice re-enters with only this entry
    # at timestamp=15, window=[5,15]
    # alice: t=8 in window → score=50, most-recent=8
    # bob:   t=5 in window → score=50, most-recent=5
    # tied at 50; bob most-recent (5) < alice most-recent (8) → bob first
    result = lb.top(2, timestamp=15)
    assert result == ["bob", "alice"]
