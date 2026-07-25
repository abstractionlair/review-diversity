from __future__ import annotations
from typing import Callable


class TimedRateLimiter:
    """
    Per-key token-bucket rate limiter with injected clock.

    Each key gets its own bucket that refills at `refill_rate` tokens/second
    up to `capacity` tokens.  The clock is provided as a callable so that
    tests can control time deterministically.
    """

    def __init__(self, capacity: int, refill_rate: float, clock: Callable[[], float]) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if refill_rate <= 0:
            raise ValueError("refill_rate must be > 0")
        self._capacity = capacity
        self._refill_rate = refill_rate
        self._clock = clock
        # key -> [tokens: float, last_refill_time: float]
        self._buckets: dict[str, list[float]] = {}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _compute_tokens(self, tokens: float, last_time: float) -> tuple[float, float]:
        """
        Compute the updated token count and new refill timestamp.

        Returns (new_tokens, new_last_time).  Does NOT write to any bucket —
        callers decide whether to persist the result.
        """
        now = self._clock()
        elapsed = now - last_time
        if elapsed < 0:
            elapsed = 0.0
        new_tokens = min(float(self._capacity), tokens + elapsed * self._refill_rate)
        return new_tokens, now

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def acquire(self, key: str, tokens: int = 1) -> bool:
        """
        Attempt to consume `tokens` tokens from the bucket for `key`.

        Creates the bucket (full) on first access.  Refills before checking.
        Returns True and deducts tokens on success; returns False otherwise.
        """
        if key not in self._buckets:
            now = self._clock()
            self._buckets[key] = [float(self._capacity), now]

        bucket = self._buckets[key]
        new_tokens, new_time = self._compute_tokens(bucket[0], bucket[1])

        if tokens <= new_tokens:
            # Persist refilled state and deduct
            bucket[0] = new_tokens - tokens
            bucket[1] = new_time
            return True
        else:
            # Persist refilled state WITHOUT deducting (failed acquire)
            bucket[0] = new_tokens
            bucket[1] = new_time
            return False

    def get_tokens(self, key: str) -> float:
        """
        Return the current (refill-adjusted) token count for `key`.

        Non-mutating: does not update the stored bucket state.
        If `key` has no bucket, returns capacity (a new bucket would be full).
        """
        if key not in self._buckets:
            return float(self._capacity)

        bucket = self._buckets[key]
        new_tokens, _new_time = self._compute_tokens(bucket[0], bucket[1])
        # Clamp (compute_tokens already clamps, but be explicit)
        return max(0.0, min(float(self._capacity), new_tokens))

    def reset(self, key: str) -> None:
        """
        Reset bucket for `key` to full capacity at the current clock time.

        Creates the bucket if it does not exist.
        """
        now = self._clock()
        self._buckets[key] = [float(self._capacity), now]

    def available_keys(self) -> list[str]:
        """
        Return a sorted list of all keys with active buckets.

        Keys created only via get_tokens are NOT included.
        """
        return sorted(self._buckets.keys())
