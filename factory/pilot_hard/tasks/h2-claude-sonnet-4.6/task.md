# Task: Time-Windowed Rate Limiter with Token Buckets

## Overview

Implement a `RateLimiter` class that manages per-key token bucket rate limiting with a **sliding window refill** mechanism. The class tracks multiple named "buckets", each with its own capacity and refill rate. Tokens are consumed by requests and refilled over time based on elapsed time since the last refill.

The key complexity is that **refill, consumption, and capacity enforcement all interact**: the number of available tokens at any moment depends on the bucket's capacity, the refill rate, the time elapsed since the last update, AND any tokens already consumed. Getting any one of these wrong produces incorrect behavior for all the others.

---

## Class Signature

```python
class RateLimiter:
    def __init__(self):
        ...
```

---

## Methods

### `create_bucket(key: str, capacity: int, refill_rate: float) -> None`

Register a new bucket identified by `key`.

- `capacity`: maximum number of tokens the bucket can hold (integer ≥ 1).
- `refill_rate`: tokens added per second (float > 0).
- A newly created bucket starts **full** (tokens = capacity).
- Raises `ValueError` if `key` already exists.
- Raises `ValueError` if `capacity < 1` or `refill_rate <= 0`.

### `request(key: str, tokens: int, current_time: float) -> bool`

Attempt to consume `tokens` tokens from the bucket identified by `key` at the given `current_time` (a monotonically non-decreasing float representing seconds).

**Refill logic (must happen before consumption check):**

1. Compute `elapsed = current_time - last_update_time`.
2. Add `elapsed * refill_rate` tokens to the bucket.
3. Cap tokens at `capacity` (never exceed capacity).
4. Update `last_update_time = current_time`.

**Consumption logic:**

5. If `tokens <= current_tokens` (after refill), subtract `tokens` and return `True`.
6. Otherwise, do **not** modify token count, and return `False`.

- Raises `KeyError` if `key` does not exist.
- Raises `ValueError` if `tokens < 1`.
- `current_time` will always be ≥ the last `current_time` used for that bucket.

### `get_tokens(key: str, current_time: float) -> float`

Return the **current token count** for the bucket at `current_time`, **after applying refill** (same refill logic as `request`, steps 1–4), but **without consuming any tokens** and **without modifying stored state** (i.e., this is a read-only peek — it does NOT update `last_update_time` or stored token count).

- Raises `KeyError` if `key` does not exist.

### `reset_bucket(key: str, current_time: float) -> None`

Reset the bucket to full capacity. Sets tokens to `capacity` and sets `last_update_time = current_time`.

- Raises `KeyError` if `key` does not exist.

### `get_stats(key: str) -> dict`

Return a dictionary with the following keys (reflecting **stored** state, not time-projected):

```python
{
    "capacity": int,
    "refill_rate": float,
    "tokens": float,          # current stored token count (not projected)
    "last_update_time": float,
    "total_requests": int,    # total number of request() calls made (successful or not)
    "successful_requests": int  # total number of request() calls that returned True
}
```

- Raises `KeyError` if `key` does not exist.

---

## Behavioral Edge Cases (ALL tested)

1. **Newly created bucket is full**: `get_tokens("k", 0.0)` immediately after `create_bucket("k", 10, 1.0)` returns `10.0`.

2. **Refill caps at capacity**: If a bucket has capacity 5 and refill_rate 2.0, and 10 seconds pass, tokens should be 5.0 (not 10.0).

3. **Partial refill**: If a bucket has 0 tokens, capacity 10, refill_rate 2.0, and 3 seconds pass, tokens = 6.0.

4. **Failed request does not consume tokens**: If `request` returns `False`, the token count is unchanged.

5. **`get_tokens` is non-mutating**: Calling `get_tokens` does NOT update `last_update_time`. A subsequent `request` at the same or later time must still use the original `last_update_time` for its refill calculation (not the time passed to `get_tokens`).

6. **`reset_bucket` makes bucket full regardless of current tokens**: After reset, tokens = capacity and `last_update_time` = the provided `current_time`.

7. **`get_stats` reflects stored (not projected) state**: `get_stats` does not apply refill; it returns whatever is currently stored.

8. **`total_requests` and `successful_requests` counting**: Every call to `request()` increments `total_requests`. Only `True`-returning calls increment `successful_requests`.

9. **Duplicate key raises ValueError**: `create_bucket` with an existing key raises `ValueError`.

10. **`request` on missing key raises `KeyError`**: Similarly for `get_tokens`, `reset_bucket`, `get_stats`.

11. **Interaction — refill then consume then refill again**: After consuming tokens, subsequent refill is calculated from the time of the last `request` (which updated `last_update_time`), not from `create_bucket` time.

12. **Interaction — `get_tokens` peek does not affect future `request` refill**: Two calls to `get_tokens` at different times followed by `request` must refill from the last `request`/`reset` time, not from the `get_tokens` time.

---

## Example

```python
rl = RateLimiter()
rl.create_bucket("api", capacity=10, refill_rate=2.0)

# At t=0: bucket is full (10 tokens)
assert rl.get_tokens("api", 0.0) == 10.0

# At t=0: consume 7 tokens
assert rl.request("api", 7, 0.0) == True
# 3 tokens remain

# At t=2: refill 4 tokens (2.0 * 2s), capped at 10 → 7 tokens
assert rl.get_tokens("api", 2.0) == 7.0

# Peek does NOT update state; at t=2 request: same refill calculation
assert rl.request("api", 6, 2.0) == True   # 7 - 6 = 1 token
assert rl.request("api", 2, 2.0) == False  # only 1 token left

stats = rl.get_stats("api")
assert stats["total_requests"] == 3
assert stats["successful_requests"] == 2
assert stats["tokens"] == 1.0  # stored state after last successful request
```
