from collections import deque


class RateLimiter:
    """
    Sliding-window rate limiter with a priority view of the most-loaded keys.

    Requests for a key are accepted as long as the number of requests within
    the sliding window is below the configured limit. The window slides
    continuously: timestamps older than (now - window_seconds) are discarded
    before each check.
    """

    def __init__(self, default_limit: int, window_seconds: float):
        self.default_limit = default_limit
        self.window_seconds = window_seconds
        self._history: dict[str, deque] = {}

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _purge(self, key: str, timestamp: float) -> None:
        """Discard timestamps for key that fall outside the current window."""
        if key not in self._history:
            return
        cutoff = timestamp - self.window_seconds
        dq = self._history[key]
        while dq and dq[0] < cutoff:
            dq.popleft()

    def _ensure_key(self, key: str) -> None:
        if key not in self._history:
            self._history[key] = deque()

    # ── Public API ────────────────────────────────────────────────────────────

    def record(self, key: str, timestamp: float) -> bool:
        """
        Attempt to record a request for key at timestamp.
        Returns True if the request was accepted (within limit), False otherwise.
        Expired entries are removed before the limit check.
        """
        self._ensure_key(key)
        self._purge(key, timestamp)
        dq = self._history[key]
        if len(dq) < self.default_limit:
            dq.append(timestamp)
            return True
        return False

    def get_count(self, key: str, timestamp: float) -> int:
        """
        Return the number of requests for key that are still within the window
        at the given timestamp. Expired entries are purged in-place.
        Returns 0 for unknown keys.
        """
        if key not in self._history:
            return 0
        self._purge(key, timestamp)
        return len(self._history[key])

    def top_overloaded(self, timestamp: float, n: int) -> list:
        """
        Return up to n (key, fraction) tuples for the keys with the highest
        load fraction (valid_count / default_limit), sorted descending by
        fraction and ascending by key name when fractions are equal.
        Keys with no valid requests are excluded from the result.
        """
        results = []
        for key in list(self._history.keys()):
            self._purge(key, timestamp)
            count = len(self._history[key])
            if count > 0:
                fraction = count / self.default_limit
                results.append((key, fraction))

        results.sort(key=lambda item: (-item[1], item[0]))
        return results[:n]
