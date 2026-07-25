# Task: Time-Windowed Rate Limiter with Token Bucket and Priority Queue

## Overview

Implement a `RateLimiter` class that combines a **sliding-window token bucket** with a **priority queue of pending requests**. Callers submit requests with a priority; the limiter grants tokens when available, preferring higher-priority requests. The internal state of the token bucket, the pending queue, and the grant history all interact.

## Class Signature

```python
class RateLimiter:
    def __init__(self, capacity: int, refill_rate: float, window: float):
        ...
```

- `capacity`: maximum number of tokens the bucket can hold (integer ≥ 1).
- `refill_rate`: tokens added per second (float > 0).
- `window`: length of the sliding window in seconds used to track granted requests (float > 0).

**Time is injected** — every method that involves time accepts a `now: float` parameter (seconds, monotonically non-decreasing). The limiter never calls `time.time()` itself.

---

## Methods

### `add_request(request_id: str, priority: int, now: float) -> None`

Enqueue a pending request.

- `request_id`: unique string identifier.
- `priority`: integer; **higher value = higher priority**.
- `now`: current time.
- If a request with the same `request_id` is already pending (not yet granted or cancelled), raise `ValueError`.
- Does **not** attempt to grant the request immediately; use `tick()` for that.

---

### `tick(now: float) -> list[str]`

Advance the limiter's clock to `now`, refill tokens, and grant as many pending requests as possible (highest priority first; ties broken by **earlier submission time**, i.e. smaller `now` at `add_request` call; if submission times are also equal, break ties by **lexicographically smaller `request_id`**).

Returns a **list of `request_id`s** that were granted in this tick, in the order they were granted (highest priority first, then tie-breaking as above).

- Refill formula: `new_tokens = min(capacity, current_tokens + refill_rate * elapsed)` where `elapsed = now - last_tick_time`. On the very first `tick`, elapsed is measured from time `0.0` (i.e., the limiter starts at time `0.0` with `0` tokens).
- After refilling, grant tokens to pending requests one at a time (each grant consumes exactly **1 token**), in priority order, until either no tokens remain (fractional tokens do not count — only `floor(current_tokens)` tokens are available to grant) or no pending requests remain.
- Granted requests are removed from the pending queue and recorded in the grant history with their grant time.
- `now` must be ≥ the `now` of the last `tick` call; if not, raise `ValueError`.

---

### `cancel(request_id: str) -> bool`

Cancel a pending request.

- Returns `True` if the request was found in the pending queue and removed.
- Returns `False` if the request does not exist in the pending queue (either never added, already granted, or already cancelled).

---

### `get_granted_count(now: float) -> int`

Return the number of requests granted **within the sliding window** `(now - window, now]` (exclusive on the left, inclusive on the right).

- Uses the `window` parameter from `__init__`.
- Does **not** refill tokens or advance the clock.
- Counts only requests whose grant time `t` satisfies `now - window < t ≤ now`.

---

### `pending_count() -> int`

Return the number of requests currently in the pending queue (not yet granted or cancelled).

---

## Behavioral Edge Cases

1. **Token accumulation**: tokens accumulate between ticks but never exceed `capacity`. If `refill_rate * elapsed` would push tokens above `capacity`, they are capped.

2. **Fractional tokens**: only `math.floor(current_tokens)` tokens are available to grant in any single tick. E.g. if tokens = 1.7, only 1 grant is made.

3. **Priority tie-breaking — submission time**: if two requests have the same priority, the one submitted earlier (smaller `now` at `add_request`) is granted first.

4. **Priority tie-breaking — request_id**: if two requests have the same priority AND the same submission time, the one with the lexicographically smaller `request_id` is granted first.

5. **Sliding window exclusivity**: `get_granted_count` uses a half-open interval `(now - window, now]`. A request granted at exactly `now - window` is **NOT** counted.

6. **`add_request` duplicate detection**: only pending requests trigger `ValueError`. A previously granted or cancelled request with the same ID can be re-added.

7. **`tick` with no pending requests**: valid; just refills tokens and returns `[]`.

8. **`tick` called before any `add_request`**: valid; tokens accumulate.

9. **`cancel` on granted/unknown request**: returns `False` silently.

10. **Multiple ticks without `add_request`**: tokens accumulate (capped at capacity) across multiple ticks.

11. **Zero elapsed time on first `tick` at `now=0.0`**: elapsed = 0.0 − 0.0 = 0, so 0 tokens added. Bucket starts empty.

12. **Re-adding a cancelled or granted request_id**: allowed (no error).

---

## Example

```python
rl = RateLimiter(capacity=3, refill_rate=1.0, window=5.0)
rl.add_request("a", priority=1, now=0.0)
rl.add_request("b", priority=2, now=0.0)
rl.add_request("c", priority=1, now=0.0)
granted = rl.tick(now=3.0)
# elapsed=3.0, tokens=min(3,0+3.0)=3, floor=3
# grant order: "b"(p=2), then "a" and "c" both p=1 same time → lex: "a" < "c"
# granted = ["b", "a", "c"]
assert granted == ["b", "a", "c"]
assert rl.pending_count() == 0
assert rl.get_granted_count(now=5.0) == 3   # all within (0, 5]
assert rl.get_granted_count(now=3.0) == 3   # all within (-2, 3] → all at t=3
```
