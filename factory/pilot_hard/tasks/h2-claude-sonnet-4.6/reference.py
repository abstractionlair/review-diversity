from __future__ import annotations


class RateLimiter:
    """
    Per-key token bucket rate limiter with sliding-window refill.

    Each bucket has:
      - capacity       : maximum tokens
      - refill_rate    : tokens per second
      - tokens         : current stored token count
      - last_update_time : time of last request() or reset_bucket() call
      - total_requests / successful_requests : counters
    """

    def __init__(self) -> None:
        # key -> dict with bucket state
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
        Mutate bucket in-place: add elapsed * refill_rate tokens, cap at
        capacity, and update last_update_time.
        """
        elapsed = current_time - bucket["last_update_time"]
        new_tokens = bucket["tokens"] + elapsed * bucket["refill_rate"]
        bucket["tokens"] = min(new_tokens, bucket["capacity"])
        bucket["last_update_time"] = current_time

    def _projected_tokens(self, bucket: dict, current_time: float) -> float:
        """
        Return what the token count would be after refill at current_time,
        WITHOUT modifying the bucket (used by get_tokens).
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
            "tokens": float(capacity),   # starts full
            "last_update_time": 0.0,
            "total_requests": 0,
            "successful_requests": 0,
        }

    def request(self, key: str, tokens: int, current_time: float) -> bool:
        bucket = self._get_bucket(key)   # raises KeyError if missing
        if tokens < 1:
            raise ValueError("tokens must be >= 1.")

        # Step 1–4: refill (mutates bucket)
        self._apply_refill(bucket, current_time)

        # Step 5–6: consume or reject
        bucket["total_requests"] += 1
        if tokens <= bucket["tokens"]:
            bucket["tokens"] -= tokens
            bucket["successful_requests"] += 1
            return True
        return False

    def get_tokens(self, key: str, current_time: float) -> float:
        bucket = self._get_bucket(key)   # raises KeyError if missing
        return self._projected_tokens(bucket, current_time)

    def reset_bucket(self, key: str, current_time: float) -> None:
        bucket = self._get_bucket(key)   # raises KeyError if missing
        bucket["tokens"] = float(bucket["capacity"])
        bucket["last_update_time"] = current_time

    def get_stats(self, key: str) -> dict:
        bucket = self._get_bucket(key)   # raises KeyError if missing
        return {
            "capacity": bucket["capacity"],
            "refill_rate": bucket["refill_rate"],
            "tokens": bucket["tokens"],
            "last_update_time": bucket["last_update_time"],
            "total_requests": bucket["total_requests"],
            "successful_requests": bucket["successful_requests"],
        }
