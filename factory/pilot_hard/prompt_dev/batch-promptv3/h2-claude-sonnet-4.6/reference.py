from __future__ import annotations


class RateLimiter:
    """
    Per-key token bucket rate limiter with sliding-window refill.

    Each key has:
      - tokens: current token count (float)
      - capacity: max tokens
      - refill_rate: tokens per second
      - last_refill_time: timestamp of last refill (set on consume/creation)
    """

    def __init__(self, default_capacity: int, refill_rate: float) -> None:
        self._default_capacity = default_capacity
        self._default_refill_rate = refill_rate
        # buckets[key] = {"tokens": float, "capacity": int, "rate": float, "last_refill": float}
        self._buckets: dict[str, dict] = {}

    # ------------------------------------------------------------------ #
    # Internal helpers                                                     #
    # ------------------------------------------------------------------ #

    def _refilled_tokens(self, key: str, current_time: float) -> float:
        """Return token count after refill at current_time WITHOUT mutating state."""
        bucket = self._buckets[key]
        elapsed = current_time - bucket["last_refill"]
        new_tokens = bucket["tokens"] + bucket["rate"] * elapsed
        return min(new_tokens, bucket["capacity"])

    def _apply_refill(self, key: str, current_time: float) -> None:
        """Mutate bucket: apply refill up to current_time."""
        bucket = self._buckets[key]
        bucket["tokens"] = self._refilled_tokens(key, current_time)
        bucket["last_refill"] = current_time

    # ------------------------------------------------------------------ #
    # Public API                                                           #
    # ------------------------------------------------------------------ #

    def configure(self, key: str, capacity: int, refill_rate: float) -> None:
        if key not in self._buckets:
            # New key: start full, last_refill_time=0.0 so first consume
            # will refill from epoch (effectively starting full regardless).
            self._buckets[key] = {
                "tokens": float(capacity),
                "capacity": capacity,
                "rate": refill_rate,
                "last_refill": 0.0,
            }
        else:
            bucket = self._buckets[key]
            bucket["capacity"] = capacity
            bucket["rate"] = refill_rate
            # Clamp current tokens to new capacity
            if bucket["tokens"] > capacity:
                bucket["tokens"] = float(capacity)
            # last_refill is intentionally NOT changed

    def consume(self, key: str, tokens: int, current_time: float) -> bool:
        if key not in self._buckets:
            # Create new bucket: full, last_refill_time = current_time
            self._buckets[key] = {
                "tokens": float(self._default_capacity),
                "capacity": self._default_capacity,
                "rate": self._default_refill_rate,
                "last_refill": current_time,
            }
        # Apply refill
        self._apply_refill(key, current_time)
        bucket = self._buckets[key]
        if bucket["tokens"] >= tokens:
            bucket["tokens"] -= tokens
            return True
        return False

    def remaining(self, key: str, current_time: float) -> float:
        if key not in self._buckets:
            return float(self._default_capacity)
        # Peek without mutating
        return self._refilled_tokens(key, current_time)

    def purge_stale(self, current_time: float, idle_threshold: float) -> list[str]:
        to_purge = []
        for key, bucket in self._buckets.items():
            # Compute refilled tokens without mutating
            elapsed = current_time - bucket["last_refill"]
            refilled = min(
                bucket["tokens"] + bucket["rate"] * elapsed,
                bucket["capacity"],
            )
            is_full = refilled >= bucket["capacity"]
            is_idle = elapsed > idle_threshold
            if is_full and is_idle:
                to_purge.append(key)
        # Remove purged keys
        for key in to_purge:
            del self._buckets[key]
        return sorted(to_purge)
