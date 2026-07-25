# Task: Time-Windowed Leaderboard with Score History

## Overview

Implement a `Leaderboard` class that tracks player scores over time, supports score updates, and can compute rankings within a sliding time window. The behaviors interact: ranking depends on score aggregation, which depends on the time-window filtering, which depends on the timestamp tracking maintained during updates.

## Class Signature

```python
class Leaderboard:
    def __init__(self, window: int):
        ...
```

- `window`: the number of most-recent seconds to consider when computing scores. A score entry at time `t` is included in a query at time `now` if and only if `t >= now - window` (i.e., the window is **inclusive** on both ends).

## Methods

### `record(player: str, score: int, timestamp: int) -> None`

Record a score event for `player` with value `score` at the given `timestamp`.

- A player may have multiple score entries recorded at different (or the same) timestamps.
- Scores are **additive**: a player's effective score for any query is the **sum** of all their individual score entries that fall within the time window.
- `timestamp` values are non-negative integers (seconds). They may arrive **out of order** across different players, but for a single player, you may assume timestamps are non-decreasing.
- `score` is a positive integer.

### `top(k: int, timestamp: int) -> list[str]`

Return the names of the top-`k` players by their windowed score at the given `timestamp`, as a **list sorted in descending order of score**.

- Only score entries `e` where `e.timestamp >= timestamp - window` are included.
- If two players are tied in windowed score, **the player whose most-recent score entry (among entries within the window) has the earlier timestamp ranks higher** (i.e., the player who reached that score "first" wins the tie). If their most-recent in-window entry timestamps are also equal, break ties **alphabetically by player name (ascending)**.
- If there are fewer than `k` players with any score entries in the window, return all such players (fewer than `k`).
- Returns an empty list if no players have entries in the window.

### `remove_player(player: str) -> None`

Remove all score history for `player`. After this call, the player has no entries and will not appear in any future `top()` results until `record()` is called again.

- If `player` does not exist, this is a no-op.

### `player_score(player: str, timestamp: int) -> int`

Return the windowed score for `player` at the given `timestamp` (sum of all their entries within the window).

- Returns `0` if the player does not exist or has no entries within the window.

## Behavioral Details and Edge Cases

1. **Additive scores**: Multiple `record()` calls for the same player accumulate. `player_score("alice", t)` after two records of 10 and 20 (both in-window) returns 30.

2. **Window boundary**: An entry at timestamp `t` is included at query time `now` iff `t >= now - window`. Both endpoints are inclusive.

3. **Out-of-window entries**: Entries older than `now - window` are excluded from both `top()` and `player_score()`.

4. **Tie-breaking in `top()`**:
   - Primary: higher windowed score wins.
   - Secondary: earlier most-recent in-window entry timestamp wins (lower timestamp = better rank).
   - Tertiary: alphabetically earlier name wins (e.g., "alice" beats "bob").

5. **`remove_player()`** clears all history. After removal, `player_score()` returns 0 and `top()` excludes them.

6. **Players with zero in-window score** (all entries out of window) do not appear in `top()`.

7. **`k` larger than number of eligible players**: return all eligible players (fewer than `k` results).

8. **Same timestamp, multiple players**: tie-breaking by name applies.

9. **`record()` called after `remove_player()`**: the player re-enters with only the new entry.

10. **Interaction**: `top()` correctness depends on correct windowed aggregation AND correct tie-breaking, both of which depend on the timestamp records maintained by `record()`.

## Example

```python
lb = Leaderboard(window=10)
lb.record("alice", 30, timestamp=5)
lb.record("bob", 30, timestamp=3)
lb.record("alice", 10, timestamp=8)

# At timestamp=10, window=[0,10], all entries included
# alice: 30+10=40, most-recent in-window=8
# bob: 30, most-recent in-window=3
lb.top(2, timestamp=10)  # ["alice", "bob"]

# At timestamp=15, window=[5,15]
# alice: 30+10=40 (both in window: 5>=5, 8>=5)
# bob: 30 (entry at 3, which is < 5, excluded)  -> bob score = 0
lb.top(2, timestamp=15)  # ["alice"]

lb.record("bob", 40, timestamp=12)
# At timestamp=15, window=[5,15]
# alice: 40, most-recent in-window=8
# bob: 40, most-recent in-window=12
# Tied at 40; alice's most-recent in-window ts=8 < bob's 12, so alice wins
lb.top(2, timestamp=15)  # ["alice", "bob"]
```
