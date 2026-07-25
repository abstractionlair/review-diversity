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
        self._capacity = capacity
        self._refill_rate = refill_rate
        self._clock = clock
        # key -> [tokens: float, last_refill_time: float]
        self._buckets: dict[str, list[float]] = {}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _apply_refill(self, key: str) -> None:
        """
        Apply pending refill to an existing bucket, updating stored state.
        """
        bucket = self._buckets[key]
        now = self._clock()
        elapsed = now - bucket[1]
        if elapsed < 0:
            elapsed = 0.0
        new_tokens = min(float(self._capacity), bucket[0] + elapsed * self._refill_rate)
        bucket[0] = new_tokens
        bucket[1] = now  # advance last_refill_time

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

        self._apply_refill(key)
        bucket = self._buckets[key]

        if tokens <= bucket[0]:
            bucket[0] -= tokens
            return True
        else:
            # Failed: do not deduct tokens
            return False

    def get_tokens(self, key: str) -> float:
        """
        Return the current (refill-adjusted) token count for `key`.

        NOTE: This implementation incorrectly mutates stored bucket state
        (advances last_refill_time) as a side effect of the read.  A correct
        implementation would compute the refill transiently without persisting.
        """
        if key not in self._buckets:
            return float(self._capacity)

        # BUG: calls _apply_refill which mutates last_refill_time in the bucket.
        # This means that after get_tokens, the stored last_refill_time is
        # advanced to "now", so a subsequent acquire sees less elapsed time
        # than it should (the refill window is incorrectly shortened).
        self._apply_refill(key)
        bucket = self._buckets[key]
        return max(0.0, min(float(self._capacity), bucket[0]))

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
        """
        return sorted(self._buckets.keys())
