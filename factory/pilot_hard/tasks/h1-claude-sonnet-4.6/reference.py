from collections import deque


class RateLimiter:
    """
    Sliding-window rate limiter with a priority view of the most-loaded keys.
    """

    def __init__(self, default_limit: int, window_seconds: float):
        self.default_limit = default_limit
        self.window_seconds = window_seconds
        # Maps key -> deque of recorded timestamps (in non-decreasing order)
        self._history: dict[str, deque] = {}

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _purge(self, key: str, timestamp: float) -> None:
        """Remove all timestamps for key that are <= timestamp - window_seconds."""
        if key not in self._history:
            return
        cutoff = timestamp - self.window_seconds
        dq = self._history[key]
        while dq and dq[0] <= cutoff:
            dq.popleft()

    def _ensure_key(self, key: str) -> None:
        if key not in self._history:
            self._history[key] = deque()

    # ── Public API ────────────────────────────────────────────────────────────

    def record(self, key: str, timestamp: float) -> bool:
        """
        Attempt to record a request for key at timestamp.
        Returns True if the request was accepted, False if the limit was hit.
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
        Return the number of valid (non-expired) requests for key as of timestamp.
        Purges expired entries in-place but does not record a new request.
        Returns 0 for unknown keys.
        """
        if key not in self._history:
            return 0
        self._purge(key, timestamp)
        return len(self._history[key])

    def top_overloaded(self, timestamp: float, n: int) -> list:
        """
        Return up to n (key, fraction) tuples for the most-loaded keys,
        sorted descending by fraction, then ascending by key name on ties.
        Keys with zero valid requests after purging are excluded.
        """
        results = []
        for key in list(self._history.keys()):
            self._purge(key, timestamp)
            count = len(self._history[key])
            if count > 0:
                fraction = count / self.default_limit
                results.append((key, fraction))

        # Sort: descending fraction, then ascending key name for ties
        results.sort(key=lambda item: (-item[1], item[0]))
        return results[:n]
