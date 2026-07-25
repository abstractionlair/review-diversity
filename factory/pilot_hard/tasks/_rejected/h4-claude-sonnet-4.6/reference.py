from collections import defaultdict


class RateLimiter:
    """
    Combines a sliding-window counter and a token bucket to enforce two
    independent rate limits simultaneously.  A request is allowed only when
    both checks pass.
    """

    def __init__(self, window_seconds: int, window_max_requests: int,
                 bucket_capacity: int, refill_rate: float):
        self.window_seconds = window_seconds
        self.window_max_requests = window_max_requests
        self.bucket_capacity = bucket_capacity
        self.refill_rate = refill_rate

        # Per-client sliding-window log: list of timestamps of allowed requests
        self._window_log: dict[str, list[float]] = {}

        # Per-client token bucket: (current_tokens, last_refill_time)
        self._bucket: dict[str, tuple[float, float]] = {}

    # ── internal helpers ──────────────────────────────────────────────────────

    def _get_tokens_at(self, client_id: str, current_time: float) -> float:
        """
        Compute the token count for client_id at current_time, applying refill,
        without mutating stored state.
        """
        if client_id not in self._bucket:
            return float(self.bucket_capacity)
        stored_tokens, last_time = self._bucket[client_id]
        elapsed = current_time - last_time
        refilled = stored_tokens + elapsed * self.refill_rate
        return min(refilled, float(self.bucket_capacity))

    def _count_window(self, client_id: str, current_time: float) -> int:
        """
        Count requests within (current_time - window_seconds, current_time]
        without mutating stored state.
        """
        if client_id not in self._window_log:
            return 0
        cutoff = current_time - self.window_seconds
        log = self._window_log[client_id]
        # Count entries strictly greater than cutoff
        count = 0
        for ts in log:
            if ts > cutoff:
                count += 1
        return count

    # ── public API ────────────────────────────────────────────────────────────

    def allow_request(self, client_id: str, current_time: float) -> bool:
        """
        Attempt to process a request for client_id at current_time.
        Returns True iff both the sliding-window and token-bucket checks pass.
        On success, records the timestamp and deducts one token.
        On failure, leaves all state unchanged.
        """
        # Compute current token count (with refill applied)
        tokens = self._get_tokens_at(client_id, current_time)

        # Compute current window count
        window_count = self._count_window(client_id, current_time)

        # Both checks must pass
        if window_count >= self.window_max_requests:
            return False
        if tokens < 1.0:
            return False

        # --- commit the request ---

        # Update token bucket: store (tokens - 1.0) at current_time
        self._bucket[client_id] = (tokens - 1.0, current_time)

        # Append timestamp to window log (pruning old entries to save memory)
        if client_id not in self._window_log:
            self._window_log[client_id] = []
        cutoff = current_time - self.window_seconds
        # Keep only entries still inside the window (saves unbounded growth)
        pruned = [ts for ts in self._window_log[client_id] if ts > cutoff]
        pruned.append(current_time)
        self._window_log[client_id] = pruned

        return True

    def get_window_count(self, client_id: str, current_time: float) -> int:
        """
        Return the number of requests within (current_time - window_seconds,
        current_time] for client_id, without modifying state.
        """
        return self._count_window(client_id, current_time)

    def get_bucket_tokens(self, client_id: str, current_time: float) -> float:
        """
        Return the current token count for client_id after refill up to
        current_time, without modifying state.  Returns bucket_capacity for
        unknown clients.
        """
        return self._get_tokens_at(client_id, current_time)

    def reset_client(self, client_id: str) -> None:
        """
        Remove all state for client_id.  The client will be treated as brand
        new on the next interaction.
        """
        self._window_log.pop(client_id, None)
        self._bucket.pop(client_id, None)
