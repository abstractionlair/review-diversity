# Task: TimedRateLimiter

Implement a `TimedRateLimiter` class that enforces per-key token-bucket rate limiting with **manual clock injection** (no real wall-clock calls). The limiter tracks multiple independent buckets (one per string key), refills tokens based on elapsed time, and supports querying remaining capacity and resetting individual keys.

## Class Signature

```python
class TimedRateLimiter:
    def __init__(self, capacity: int, refill_rate: float, clock: callable):
        ...
```

- `capacity` (`int`): Maximum number of tokens any bucket can hold (≥ 1).
- `refill_rate` (`float`): Tokens added per second (> 0). Fractional tokens accumulate but the bucket never exceeds `capacity`.
- `clock` (`callable`): A zero-argument callable that returns the current time as a `float` (seconds). **All time measurements must use this callable exclusively** — never `time.time()` or similar.

---

## Methods

### `acquire(key: str, tokens: int = 1) -> bool`

Attempt to consume `tokens` tokens from the bucket for `key`.

- If the bucket for `key` does not yet exist, it is **created at the current clock time with a full bucket** (`capacity` tokens).
- Before checking availability, **refill** the bucket: compute `elapsed = current_time - last_refill_time`, add `elapsed * refill_rate` tokens, clamp to `capacity`, update `last_refill_time` to current clock time.
- If `tokens` ≤ current token count (after refill), deduct `tokens` and return `True`.
- Otherwise, return `False` (do **not** deduct any tokens).
- `tokens` is always ≥ 1.

### `get_tokens(key: str) -> float`

Return the current token count for `key` **after applying any pending refill** based on the current clock time.

- If `key` does not exist, return `capacity` (a new bucket would start full).
- This call **does NOT create the bucket** and **does NOT update any stored state** — it is a pure read (the bucket's stored token count and last_refill_time are not modified).
- The returned value is a `float` and is clamped to `[0, capacity]`.

### `reset(key: str) -> None`

Reset the bucket for `key` to full capacity, with `last_refill_time` set to the **current clock time**.

- If `key` does not exist, this creates the bucket (same as the first `acquire` would, but without consuming any tokens).
- After `reset`, `get_tokens(key)` must return exactly `capacity` (as a float) and subsequent `acquire` calls see a full bucket.

### `available_keys() -> list[str]`

Return a **sorted** list of all keys that currently have an active bucket (i.e. have been created via `acquire` or `reset`, but **not** merely queried via `get_tokens`).

---

## Behavioral Edge Cases (all tested)

1. **New key on `acquire`**: bucket starts full, so the first `acquire(key, 1)` on a fresh key always succeeds (assuming `capacity ≥ 1`).
2. **Fractional token accumulation**: `refill_rate` may be fractional; partial tokens accumulate across multiple `get_tokens`/`acquire` calls. A bucket at 0 tokens with rate 0.5/s has 0.5 tokens after 1 s (not enough to `acquire(key, 1)`), but 1.0 after 2 s (enough).
3. **Clamping**: refill never exceeds `capacity`. A full bucket that has had time pass remains at `capacity`, not above it.
4. **`get_tokens` is non-mutating**: calling `get_tokens` on an existing key does NOT advance `last_refill_time`. Two successive `acquire` calls separated by real time but with the same injected clock value should produce consistent results regardless of intervening `get_tokens` calls.
5. **`reset` overwrites state**: after `reset`, the bucket is full and `last_refill_time` is reset to now, so no refill "debt" from before the reset carries over.
6. **`available_keys` reflects only created buckets**: `get_tokens` on a nonexistent key does not add it to `available_keys()`.
7. **Multiple independent keys**: each key has entirely separate token counts, refill timestamps, and capacities.
8. **Interaction between `acquire` and `get_tokens`**: `acquire` modifies stored state (tokens, last_refill_time); subsequent `get_tokens` reflects those changes.
9. **`acquire` failure does not consume tokens**: a failed `acquire` leaves the token count unchanged.
10. **`reset` on existing key**: resets to full even if the bucket was partially depleted; any accumulated refill since last operation is discarded (time is reset to now).

---

## Example

```python
clock_val = 0.0
clock = lambda: clock_val

limiter = TimedRateLimiter(capacity=5, refill_rate=2.0, clock=clock)

# New key, full bucket
assert limiter.acquire("a", 3) == True   # 5 → 2 tokens
assert limiter.get_tokens("a") == 2.0    # still 2 (no time passed)

clock_val = 1.0  # 1 second passes → +2.0 tokens → min(2+2, 5) = 4
assert limiter.get_tokens("a") == 4.0   # non-mutating read
assert limiter.acquire("a", 5) == False  # 4 < 5, fails
assert limiter.get_tokens("a") == 4.0   # unchanged after failed acquire

clock_val = 1.5  # 0.5 more seconds → +1.0 tokens → 5.0 (clamped)
assert limiter.acquire("a", 5) == True   # succeeds, 5 → 0
assert limiter.available_keys() == ["a"]

limiter.reset("b")
assert limiter.available_keys() == ["a", "b"]
assert limiter.get_tokens("b") == 5.0
```
