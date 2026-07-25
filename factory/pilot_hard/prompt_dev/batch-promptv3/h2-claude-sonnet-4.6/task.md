# Task: Time-Windowed Rate Limiter with Token Buckets

Implement a `RateLimiter` class that manages per-key token bucket rate limiting with a **sliding window refill** mechanism. The class must support checking/consuming tokens, querying remaining capacity, and purging stale keys — behaviors that interact: purge eligibility depends on refill state, and refill state depends on both elapsed time and per-key bucket configuration.

## Class Signature

```python
class RateLimiter:
    def __init__(self, default_capacity: int, refill_rate: float):
        ...
```

- `default_capacity`: the maximum number of tokens any bucket can hold (used when a key is first seen).
- `refill_rate`: tokens added per second (fractional values allowed). Applied continuously (tokens accumulate in proportion to elapsed time, capped at capacity).

## Methods

### `configure(self, key: str, capacity: int, refill_rate: float) -> None`

Set a **custom** capacity and refill_rate for `key`. If `key` has never been seen before, the bucket starts **full** at the new capacity. If `key` already exists, update its capacity and rate; clamp current tokens to the new capacity if they would exceed it. Does NOT reset the last-refill timestamp.

### `consume(self, key: str, tokens: int, current_time: float) -> bool`

Attempt to consume `tokens` tokens from `key`'s bucket at `current_time`.

1. If `key` has not been seen before, create it using `default_capacity` and `default_refill_rate`, starting **full**.
2. First, **refill** the bucket: add `refill_rate * (current_time - last_refill_time)` tokens, capped at capacity. Update `last_refill_time` to `current_time`.
3. If the bucket has `>= tokens` tokens after refill, subtract them and return `True`.
4. Otherwise, return `False` (do not modify token count).

### `remaining(self, key: str, current_time: float) -> float`

Return the number of tokens that would be in the bucket at `current_time` after refill (do NOT actually update internal state — this is a read-only peek). If `key` has never been seen, return `default_capacity` (a new bucket would be full). The returned value is a `float` capped at the key's capacity.

### `purge_stale(self, current_time: float, idle_threshold: float) -> list[str]`

Remove all keys whose buckets are **full** (tokens == capacity after refill at `current_time`) **AND** whose last activity was more than `idle_threshold` seconds ago (i.e., `current_time - last_refill_time > idle_threshold`). "Last activity" means the last time `consume` or `configure` was called for that key (or creation time if never consumed/configured after creation). Return the list of purged keys in **lexicographic order**.

**Note:** `purge_stale` must apply the refill before checking fullness — a bucket that would be full after refill at `current_time` qualifies, even if it wasn't full at last-update time.

## Behavioral Details and Edge Cases

- Token counts are **floats** internally. `consume` checks `>= tokens` (integer argument).
- `remaining` never modifies internal state. It must return a peek value, not trigger side-effects.
- `configure` on a new key sets `last_refill_time` to `0.0` (epoch), so the bucket will immediately be at capacity on first use (since refill will add a huge amount, capped at capacity).
- `configure` on an existing key does NOT change `last_refill_time`; it only updates capacity and rate, then clamps tokens.
- If `consume` is called with `tokens=0`, it always returns `True` (zero tokens are always available) and still updates the refill timestamp.
- `purge_stale` does NOT call `consume`; it peeks at refilled state to decide fullness, then removes qualifying keys.
- A key created by `consume` (not by `configure`) also starts with `last_refill_time` set to `current_time` of that first `consume` call (NOT `0.0`). The bucket starts full.
- Keys purged by `purge_stale` are completely removed; a subsequent `consume` or `remaining` call on a purged key treats it as brand-new.

## Example

```python
rl = RateLimiter(default_capacity=10, refill_rate=1.0)
rl.consume("alice", 5, current_time=0.0)   # True, alice has 5 tokens left
rl.consume("alice", 3, current_time=2.0)   # True, refill 2 -> 7, consume 3 -> 4 left
rl.consume("alice", 5, current_time=2.0)   # False, only 4 left
assert rl.remaining("alice", current_time=3.0) == 5.0  # peek: 4 + 1 = 5
# alice not purged: not full
purged = rl.purge_stale(current_time=100.0, idle_threshold=5.0)
# alice: refill at 100.0 -> full (10), last_refill_time=2.0, 100-2=98 > 5 -> purged
assert purged == ["alice"]
```
