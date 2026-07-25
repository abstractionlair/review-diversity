# Task: Time-Windowed Rate Limiter with Token Bucket and Priority Queue

## Overview

Implement a `RateLimiter` class that combines a **sliding-window token bucket** with a **priority-ordered request queue**. The system tracks multiple named "clients", each with its own token bucket. When a client has insufficient tokens, requests are queued and served in priority order (lower priority number = higher priority) with tie-breaking by arrival order (earlier arrival = served first).

## Class Signature

```python
class RateLimiter:
    def __init__(self, capacity: int, refill_rate: float):
        ...
```

- `capacity`: maximum tokens per client bucket (integer ≥ 1)
- `refill_rate`: tokens added per second of elapsed time (float > 0)

## Methods

### `request(client: str, tokens: int, priority: int, timestamp: float) -> bool`

Attempt to consume `tokens` tokens for `client` at the given `timestamp`.

**Behavior:**
1. First, refill the client's bucket based on elapsed time since their last update:
   - `new_tokens = refill_rate * (timestamp - last_update_time)`
   - Add `new_tokens` to the bucket, clamping to `capacity`.
   - Update `last_update_time` to `timestamp`.
   - A brand-new client starts with a full bucket (`capacity` tokens) at the time of their first request.
2. If the client has ≥ `tokens` tokens available, consume them immediately (subtract from bucket) and return `True`.
3. Otherwise, enqueue the request as `(priority, arrival_order, client, tokens)` and return `False`.
   - `arrival_order` is a global counter incremented for every enqueued request (starts at 0).

**Constraints:** `timestamp` values are always non-decreasing for a given client (but may interleave across clients). `tokens` ≥ 1.

---

### `flush(timestamp: float) -> list[tuple[str, int]]`

Process the pending queue at the given `timestamp`. Returns a list of `(client, tokens)` tuples for every request that was successfully served, **in the order they were served**.

**Behavior:**
1. Refill ALL known clients' buckets based on elapsed time up to `timestamp` (same refill logic as above — clamp to capacity).
2. Repeatedly pop the highest-priority pending request (lowest `priority` number; ties broken by lowest `arrival_order`) and attempt to serve it:
   - If the client's current bucket has ≥ `tokens` for that request, consume them and add `(client, tokens)` to the results.
   - If not, **skip** that request for now (leave it in the queue — do NOT discard it).
3. Stop when no pending request can be served (i.e., one full pass through all remaining queued requests finds none serviceable).
4. Return the list of served `(client, tokens)` tuples in the order they were served.

**Important:** "Stop when no pending request can be served" means: attempt requests in priority order; if the current highest-priority request cannot be served, check the next one, and so on, until a complete pass finds nothing serviceable.

---

### `queue_snapshot() -> list[tuple[int, int, str, int]]`

Return the current pending queue contents as a sorted list of `(priority, arrival_order, client, tokens)` tuples, sorted by `(priority, arrival_order)` ascending. Does not modify any state.

---

### `bucket_level(client: str) -> float`

Return the current token count for `client`. If the client is unknown, return `0.0`. Does not refill; returns the stored value as-is.

---

## Edge Cases and Behavioral Details

1. **New client first request**: starts with `capacity` tokens (full bucket), then immediately attempts to consume `tokens`. If `capacity >= tokens`, returns `True`; otherwise enqueues and returns `False`.
2. **Refill clamping**: tokens never exceed `capacity`.
3. **flush() refills all clients first**, including clients with no pending requests — their buckets are updated.
4. **flush() skipping**: if the top-priority request can't be served, move to the next; if that one CAN be served, serve it. Continue until a full pass over all remaining queued items finds none serviceable.
5. **arrival_order tie-breaking**: global counter, not per-client. Earlier enqueue = lower number = served first.
6. **flush() returns empty list** if queue is empty or no requests can be served.
7. **Repeated flush()**: requests not served in one flush remain in the queue for future flush() calls.
8. **bucket_level()** returns the stored level with no side effects.
9. **Zero elapsed time**: refill adds 0 tokens; bucket unchanged.
10. **Multiple flush() calls**: each call refills based on the timestamp passed to that flush call.
