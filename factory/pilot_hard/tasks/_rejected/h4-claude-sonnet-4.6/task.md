# Task: Time-Windowed Rate Limiter with Token Bucket

Implement a `RateLimiter` class that combines a **sliding-window counter** with a **token bucket** to enforce two independent rate limits simultaneously. A request is allowed only if it passes **both** checks.

## Class Signature

```python
class RateLimiter:
    def __init__(self, window_seconds: int, window_max_requests: int,
                 bucket_capacity: int, refill_rate: float):
        ...

    def allow_request(self, client_id: str, current_time: float) -> bool:
        ...

    def get_window_count(self, client_id: str, current_time: float) -> int:
        ...

    def get_bucket_tokens(self, client_id: str, current_time: float) -> float:
        ...

    def reset_client(self, client_id: str) -> None:
        ...
```

## Constructor Parameters

- `window_seconds` (`int`): The width of the sliding time window in seconds.
- `window_max_requests` (`int`): Maximum number of requests allowed within the sliding window per client.
- `bucket_capacity` (`int`): Maximum number of tokens in the token bucket per client.
- `refill_rate` (`float`): Tokens added per second to each client's bucket.

## Method Descriptions

### `allow_request(client_id: str, current_time: float) -> bool`

Attempt to process a request for `client_id` at `current_time`.

Returns `True` if **both** of the following conditions hold at the moment of the call:
1. **Sliding window check**: The number of recorded requests for this client within `(current_time - window_seconds, current_time]` is strictly less than `window_max_requests` **before** counting this request.
2. **Token bucket check**: The client's bucket (after applying any token refill up to `current_time`) contains at least 1.0 token.

If **both** checks pass:
- Record the current request timestamp in the sliding window log for this client.
- Deduct exactly 1.0 token from the bucket.
- Return `True`.

If **either** check fails:
- Do **not** record the timestamp.
- Do **not** deduct any token.
- Return `False`.

**New clients** (first time seen) start with a full bucket (`bucket_capacity` tokens) and an empty window log.

### `get_window_count(client_id: str, current_time: float) -> int`

Returns the number of requests recorded for `client_id` within the window `(current_time - window_seconds, current_time]`.

This method does **not** modify any state (no recording, no token changes). It does **not** create a new client entry if the client has never been seen.

### `get_bucket_tokens(client_id: str, current_time: float) -> float`

Returns the current number of tokens available for `client_id` after applying refill up to `current_time`, capped at `bucket_capacity`.

This method does **not** modify any state. It does **not** create a new client entry if the client has never been seen. If the client has never been seen, return `bucket_capacity` (they would start full).

### `reset_client(client_id: str) -> None`

Remove all state for `client_id`. After a reset, the client is treated as brand new (full bucket, empty window log) on the next request.

## Behavioral Edge Cases

1. **Sliding window boundary**: A timestamp at exactly `current_time - window_seconds` is **outside** the window (strict inequality: the window is `(current_time - window_seconds, current_time]`). A timestamp at `current_time - window_seconds + epsilon` is inside.

2. **Token bucket refill cap**: Tokens are capped at `bucket_capacity`. If `elapsed * refill_rate` would push tokens above capacity, they remain at capacity.

3. **Refill on read vs. write**: `get_bucket_tokens` computes the refilled value without storing it. `allow_request` applies the refill **before** checking, and the stored token count is updated only when the request is allowed (deduct 1.0 from refilled value).

4. **Both checks must pass**: If the window is full but the bucket has tokens, the request is denied and nothing changes. If the bucket is empty but the window has room, the request is denied and nothing changes.

5. **Window log only grows on successful requests**: Denied requests do not add a timestamp to the window log.

6. **Interaction between allow and get methods**: `get_window_count` and `get_bucket_tokens` reflect the state **after** all previous `allow_request` calls (successful ones). They compute window trimming and token refill on the fly without mutating state.

7. **reset_client** on an unknown client is a no-op (no error).

8. **Multiple clients are independent**: State for `"alice"` does not affect state for `"bob"`.

9. **Zero elapsed time**: If `allow_request` is called twice with the same `current_time`, refill adds 0 tokens on the second call.

10. **Fractional tokens**: `get_bucket_tokens` returns a `float`. After a refill of 0.5 seconds at rate 1.0, the bucket has `prev_tokens + 0.5` (capped at capacity).

## Example

```python
rl = RateLimiter(window_seconds=10, window_max_requests=3,
                 bucket_capacity=5, refill_rate=1.0)

rl.allow_request("alice", 100.0)  # True  (window=1, bucket=4.0)
rl.allow_request("alice", 101.0)  # True  (window=2, bucket=4.0 after +1 refill - 1 = 4.0? No: 4+1=5 cap, -1=4.0)
# Actually: after first call bucket=4.0, at t=101 refill adds 1.0 → min(4+1,5)=5, then -1 = 4.0
rl.allow_request("alice", 102.0)  # True  (window=3, bucket=4.0)
rl.allow_request("alice", 103.0)  # False (window already has 3 requests in (93,103])
```
