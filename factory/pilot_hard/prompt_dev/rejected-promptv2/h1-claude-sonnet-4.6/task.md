# Task: Time-Windowed Rate Limiter with Token Bucket and Priority Queue

## Overview

Implement a `RateLimiter` class that combines a **sliding-window token bucket** with a **priority-ordered request queue**. Requests can be submitted, and the limiter decides whether to serve them immediately (if tokens are available) or enqueue them. Enqueued requests are dequeued in **priority order** (lower priority number = higher priority), with **arrival order as a tie-breaker** (earlier arrivals dequeued first among equal priorities).

The token bucket refills over time: tokens accumulate at a fixed rate, up to a maximum capacity. Time is injected externally (via a `current_time` parameter) so the implementation is fully deterministic and testable without `time.sleep`.

---

## Class Signature

```python
class RateLimiter:
    def __init__(self, capacity: int, refill_rate: float, current_time: float = 0.0):
        ...
```

### Parameters
- `capacity` (`int`): Maximum number of tokens the bucket can hold. Also the initial token count.
- `refill_rate` (`float`): Tokens added per unit time (e.g., per second).
- `current_time` (`float`): The starting time for the limiter. Defaults to `0.0`.

---

## Methods

### `submit(request_id: str, priority: int, current_time: float) -> bool`

Attempt to serve a request immediately.

- First, **refill tokens** based on elapsed time since the last update: `new_tokens = refill_rate * (current_time - last_update_time)`. Tokens are added (floored to whole tokens only — use `math.floor`), capped at `capacity`. Update `last_update_time` to `current_time` **only when tokens are actually added** (i.e., `math.floor(new_tokens_accumulated) >= 1`); if no whole token has accumulated yet, do NOT update `last_update_time`.
- If **at least 1 token is available**, consume 1 token and return `True` (request served immediately).
- Otherwise, **enqueue** the request as a tuple `(priority, arrival_index, request_id)` into a min-heap, and return `False`.
- `arrival_index` is a monotonically increasing counter starting at `0` for the first enqueued request, incremented by 1 for each subsequent enqueue.

### `drain(n: int, current_time: float) -> list[str]`

Attempt to serve up to `n` pending requests from the queue.

- First, **refill tokens** using the same logic as `submit`.
- Dequeue up to `n` requests from the min-heap (in priority order, tie-broken by arrival index), consuming 1 token per request.
- Stop early if the bucket runs out of tokens.
- Return the list of `request_id` strings in the order they were dequeued.
- If the queue is empty or no tokens are available, return `[]`.

### `queue_snapshot() -> list[tuple[int, str]]`

Return a sorted list of all currently enqueued (not yet served) requests.

- Each element is `(priority, request_id)`.
- Sorted by `priority` ascending, then by `arrival_index` ascending (i.e., the order they would be dequeued).
- Does **not** consume tokens or modify any state.

### `status(current_time: float) -> dict`

Return a dictionary with the following keys:
- `"tokens"`: Current token count **after refilling** for `current_time` (integer, capped at `capacity`). Uses the same refill logic (floor, update `last_update_time` only on whole-token accumulation).
- `"queued"`: Number of requests currently in the queue.
- `"served"`: Total number of requests served so far (across all `submit` and `drain` calls).

---

## Behavioral Edge Cases (all tested)

1. **Initial tokens equal capacity**: A newly created `RateLimiter(5, 1.0)` starts with 5 tokens.
2. **Refill uses floor**: At `refill_rate=1.0`, going from time 0 to time 1.5 adds exactly 1 token (floor of 1.5). Going to time 2.0 from time 0 adds 2 tokens.
3. **`last_update_time` only advances on whole-token accumulation**: If only 0.4 tokens have accumulated, `last_update_time` stays at its previous value, so those fractional tokens are NOT lost — they continue accumulating from the same base.
4. **Token cap**: Tokens never exceed `capacity`.
5. **Priority ordering**: Lower priority number is dequeued first.
6. **Tie-breaking by arrival index**: Equal-priority requests are dequeued in submission order.
7. **`drain` stops when tokens run out**: Even if requests remain, drain stops when bucket is empty.
8. **`submit` enqueues when no tokens**: Returns `False` and adds to queue.
9. **`served` counter increments on both `submit` and `drain`**.
10. **`queue_snapshot` reflects current queue state without side effects**.
11. **Interaction between `submit` and `drain`**: Requests enqueued by `submit` are visible to `drain`.
12. **Fractional token accumulation persists across multiple calls**: The un-advanced `last_update_time` means partial progress is preserved.

---

## Example

```python
rl = RateLimiter(capacity=2, refill_rate=1.0, current_time=0.0)
# Tokens: 2

rl.submit("A", priority=1, current_time=0.0)  # True, tokens: 1
rl.submit("B", priority=2, current_time=0.0)  # True, tokens: 0
rl.submit("C", priority=1, current_time=0.0)  # False, enqueued (arrival 0)
rl.submit("D", priority=1, current_time=0.0)  # False, enqueued (arrival 1)
rl.submit("E", priority=0, current_time=0.0)  # False, enqueued (arrival 2)

# queue: [(0, 2, "E"), (1, 0, "C"), (1, 1, "D")]
rl.queue_snapshot()  # [(0, "E"), (1, "C"), (1, "D")]

# At time=1.0: 1 new token → tokens=1
rl.drain(3, current_time=1.0)  # ["E"]  (only 1 token available)

# At time=3.0: 2 more tokens → tokens=2
rl.drain(3, current_time=3.0)  # ["C", "D"]

rl.status(current_time=3.0)  # {"tokens": 0, "queued": 0, "served": 5}
```
