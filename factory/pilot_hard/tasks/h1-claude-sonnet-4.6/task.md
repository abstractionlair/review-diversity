# Task: Time-Windowed Rate Limiter with Priority Queue

## Overview

Implement a `RateLimiter` class that enforces per-key request rate limits using a sliding-window algorithm, combined with a priority queue that tracks which keys are "most overloaded" (have used the highest fraction of their quota). The behaviors interact: the sliding window determines how many requests count toward quota, the quota fraction determines priority ordering, and the eviction of expired timestamps affects both.

## Class Signature

```python
class RateLimiter:
    def __init__(self, default_limit: int, window_seconds: float):
        ...
```

- `default_limit`: maximum number of requests allowed per key within any sliding window of `window_seconds`.
- `window_seconds`: the duration of the sliding window in seconds.

## Methods

### `record(key: str, timestamp: float) -> bool`

Attempt to record a request for `key` at the given `timestamp`.

- **Purge expired entries first**: before checking the count, remove all timestamps for `key` that are strictly older than `timestamp - window_seconds` (i.e., keep timestamps `t` where `t > timestamp - window_seconds`).
- If the number of remaining (non-expired) timestamps for `key` is **strictly less than** `default_limit`, record the request (append `timestamp` to `key`'s history) and return `True`.
- Otherwise, do **not** record the request and return `False`.
- `timestamp` values for a given key will be non-decreasing across calls (you will not receive an earlier timestamp for the same key than a previous call).

### `get_count(key: str, timestamp: float) -> int`

Return the number of valid (non-expired) requests for `key` as of `timestamp`.

- Purge expired entries (same rule as `record`) before counting.
- Do **not** record a new request; do **not** modify stored timestamps beyond purging.
- If `key` has never been seen, return `0`.
- This method **does** update the stored history for `key` (purging happens in-place).

### `top_overloaded(timestamp: float, n: int) -> list[tuple[str, float]]`

Return the `n` keys with the highest **load fraction** as of `timestamp`.

- **Load fraction** for a key = `(number of valid requests in window) / default_limit`. Computed after purging expired entries for each key.
- Return a list of `(key, fraction)` tuples, sorted in **descending** order of fraction.
- **Tie-breaking**: if two keys have the same fraction, sort them in **ascending lexicographic** order of key name.
- If fewer than `n` keys have been seen (ever recorded at least one request), return all of them (still sorted, no padding).
- Keys whose valid count drops to `0` after purging are **excluded** from the result.
- The fractions in the returned tuples must be the exact float values `count / default_limit`.

## Interaction Contract

The three methods interact in the following ways:

1. `record` purges and updates history; `get_count` purges (but does not add); `top_overloaded` purges all known keys. All three share the same underlying per-key timestamp deques.
2. After `top_overloaded` purges expired entries, subsequent `get_count` or `record` calls on those keys will see the already-purged state.
3. The load fraction used by `top_overloaded` is computed from the same window logic as `record` and `get_count`.

## Edge Cases (all tested)

- A key with all timestamps expired is excluded from `top_overloaded` results.
- `top_overloaded` with `n` larger than the number of active keys returns fewer than `n` results.
- Tie-breaking by lexicographic key name is tested with multiple keys at identical fractions.
- Calling `get_count` on an unknown key returns `0` and does not crash.
- A request exactly at `timestamp - window_seconds` (not strictly greater) is **expired** and is **not** counted.
- `record` returning `False` does not add the timestamp to history.
- The fraction in `top_overloaded` is exactly `count / default_limit` as a Python float.

## Example

```python
rl = RateLimiter(default_limit=3, window_seconds=10.0)

rl.record("alice", 1.0)   # True  (count=1)
rl.record("alice", 5.0)   # True  (count=2)
rl.record("alice", 9.0)   # True  (count=3)
rl.record("alice", 10.0)  # False (count still 3, limit reached)

# At t=11.0: timestamp 1.0 is expired (1.0 <= 11.0 - 10.0 = 1.0, not strictly greater)
rl.get_count("alice", 11.0)  # 2  (timestamps 5.0 and 9.0 remain)

rl.record("bob", 8.0)   # True
rl.record("bob", 9.0)   # True

# At t=11.0: alice has 2/3, bob has 2/3
top = rl.top_overloaded(11.0, 2)
# [("alice", 2/3), ("bob", 2/3)]  — tie broken by lex order
```
