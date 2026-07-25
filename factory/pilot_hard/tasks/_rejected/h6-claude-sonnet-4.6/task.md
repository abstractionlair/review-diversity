# Task: Time-Windowed Leaderboard with Score History

Implement a `Leaderboard` class that tracks player scores over time, supports time-windowed queries, and maintains a history of score changes for rollback.

## Overview

The leaderboard tracks scores for named players. Each score update is stamped with a logical timestamp (a positive integer). The leaderboard supports querying the top-N players within a time window, computing score deltas, and rolling back to a previous timestamp.

## Class Signature

```python
class Leaderboard:
    def __init__(self):
        ...
```

## Methods

### `record(player: str, score: int, timestamp: int) -> None`

Record a score for `player` at the given `timestamp`. The `score` is an **absolute** value (not a delta) — it replaces the player's score as of that timestamp.

- `timestamp` must be a positive integer.
- Multiple calls with the **same** `player` and **same** `timestamp` overwrite the previous entry (last write wins).
- Scores can be any integer (including negative).
- Players are implicitly created on first `record`.

### `top(n: int, since: int, until: int) -> list[tuple[str, int]]`

Return the top `n` players by their **effective score** within the time window `[since, until]` (both endpoints inclusive).

A player's **effective score** for a window is their score from the **latest `record` call with `timestamp <= until`**, provided that timestamp is also `>= since`. If a player has no record in `[since, until]`, they are **excluded** from the results.

- Returns a list of `(player_name, effective_score)` tuples, sorted **descending** by score.
- Ties in score are broken by player name **ascending** (lexicographic order).
- If `n` is greater than the number of qualifying players, return all qualifying players (fewer than `n` entries).
- If no players qualify, return an empty list.

### `delta(player: str, t1: int, t2: int) -> int`

Return the change in score for `player` between timestamps `t1` and `t2`, where `t1 < t2`.

- The score at timestamp `t` is defined as the player's score from the **latest record with timestamp `<= t`** (i.e. the most recent record at or before `t`).
- If the player has no record at or before `t1`, their score at `t1` is treated as `0`.
- If the player has no record at or before `t2`, their score at `t2` is treated as `0`.
- Raises `KeyError` if `player` has never been recorded at all.
- `t1` and `t2` do not need to correspond to actual recorded timestamps.

### `rollback(timestamp: int) -> None`

Remove all records with `timestamp > rollback_timestamp` (i.e. strictly greater than the given value). After rollback, the leaderboard state is as if those records were never made.

- After rollback, any subsequent `record`, `top`, or `delta` calls operate on the post-rollback state.
- Rolling back to a timestamp before any records results in an empty leaderboard.
- Rolling back to a timestamp equal to or after the latest record is a no-op.

## Behavioral Edge Cases

1. **`top` with window containing no records**: returns `[]`.
2. **`top` with `n=0`**: returns `[]`.
3. **`delta` for unknown player**: raises `KeyError`.
4. **`delta` when player has no record at or before `t1`**: score at `t1` is `0`, so delta is `score_at_t2 - 0`.
5. **`delta` when player has no record at or before `t2`**: score at `t2` is `0`, so delta is `0 - score_at_t1`.
6. **`rollback` then `record`**: new records after rollback are valid; rolled-back records are gone.
7. **`rollback` then `top`**: top only sees post-rollback records.
8. **`rollback` then `delta`**: delta uses only post-rollback records; if player has no remaining records, raises `KeyError`.
9. **Tie-breaking in `top`**: equal scores sorted by player name ascending.
10. **Overwrite same timestamp**: last `record` call for same player+timestamp wins; only one entry exists for that player+timestamp.
11. **`top` window `[since, until]`**: a player's qualifying record must have `since <= record_timestamp <= until`; the player's score is from the latest such record.
12. **Multiple records for one player**: `top` and `delta` use the latest timestamp `<= until` (for `top`) or `<= t` (for `delta`).

## Interaction Dependencies

- `top` correctness depends on both `record` (to populate state) and the window-filtering logic.
- `delta` correctness depends on `record` (state) and the "score at time t" lookup shared with `top`.
- `rollback` correctness interacts with all three: it must correctly prune the state that `top`, `delta`, and future `record` calls depend on.
- Overwrite (same player+timestamp) interacts with `top` tie-breaking and `delta` computation.
