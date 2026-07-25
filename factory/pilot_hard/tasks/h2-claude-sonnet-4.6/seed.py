from __future__ import annotations


class RateLimiter:
    """
    Per-key token bucket rate limiter with sliding-window refill.

    Each bucket has:
      - capacity       : maximum tokens
      - refill_rate    : tokens per second
      - tokens         : current stored token count
      - last_update_time : time of last mutating operation
      - total_requests / successful_requests : counters
    """

    def __init__(self) -> None:
        self._buckets: dict[str, dict] = {}

    # ------------------------------------------------------------------ #
    # Internal helpers
    # ------------------------------------------------------------------ #

    def _get_bucket(self, key: str) -> dict:
        if key not in self._buckets:
            raise KeyError(key)
        return self._buckets[key]

    def _apply_refill(self, bucket: dict, current_time: float) -> None:
        """
        Add elapsed * refill_rate tokens to the bucket, cap at capacity,
        and advance last_update_time to current_time.
        """
        elapsed = current_time - bucket["last_update_time"]
        new_tokens = bucket["tokens"] + elapsed * bucket["refill_rate"]
        bucket["tokens"] = min(new_tokens, bucket["capacity"])
        bucket["last_update_time"] = current_time

    def _projected_tokens(self, bucket: dict, current_time: float) -> float:
        """
        Compute the token count at current_time without mutating the bucket.
        Applies the same refill arithmetic as _apply_refill.
        """
        elapsed = current_time - bucket["last_update_time"]
        projected = bucket["tokens"] + elapsed * bucket["refill_rate"]
        return min(projected, float(bucket["capacity"]))

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #

    def create_bucket(
        self, key: str, capacity: int, refill_rate: float
    ) -> None:
        if key in self._buckets:
            raise ValueError(f"Bucket '{key}' already exists.")
        if capacity < 1:
            raise ValueError("capacity must be >= 1.")
        if refill_rate <= 0:
            raise ValueError("refill_rate must be > 0.")

        self._buckets[key] = {
            "capacity": capacity,
            "refill_rate": refill_rate,
            "tokens": float(capacity),
            "last_update_time": 0.0,
            "total_requests": 0,
            "successful_requests": 0,
        }

    def request(self, key: str, tokens: int, current_time: float) -> bool:
        bucket = self._get_bucket(key)
        if tokens < 1:
            raise ValueError("tokens must be >= 1.")

        # Refill before checking availability
        self._apply_refill(bucket, current_time)

        bucket["total_requests"] += 1
        if tokens <= bucket["tokens"]:
            bucket["tokens"] -= tokens
            bucket["successful_requests"] += 1
            return True
        return False

    def get_tokens(self, key: str, current_time: float) -> float:
        bucket = self._get_bucket(key)
        # Apply the refill and record the new time so that future calls
        # measure elapsed time from this point forward.
        self._apply_refill(bucket, current_time)
        return bucket["tokens"]

    def reset_bucket(self, key: str, current_time: float) -> None:
        bucket = self._get_bucket(key)
        bucket["tokens"] = float(bucket["capacity"])
        bucket["last_update_time"] = current_time

    def get_stats(self, key: str) -> dict:
        bucket = self._get_bucket(key)
        return {
            "capacity": bucket["capacity"],
            "refill_rate": bucket["refill_rate"],
            "tokens": bucket["tokens"],
            "last_update_time": bucket["last_update_time"],
            "total_requests": bucket["total_requests"],
            "successful_requests": bucket["successful_requests"],
        }
