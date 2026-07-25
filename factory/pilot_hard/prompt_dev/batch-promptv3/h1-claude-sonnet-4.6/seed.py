import math


class RateLimiter:
    """
    Partial implementation of the sliding-window token bucket rate limiter.

    Token refill and basic granting work correctly.
    Priority ordering is implemented but tie-breaking is INCOMPLETE:
    when priorities are equal, requests are ordered only by submission time —
    the secondary lexicographic tie-break on request_id is missing.
    (The sort key uses only (-priority, submit_time) instead of
    (-priority, submit_time, request_id).)
    """

    def __init__(self, capacity: int, refill_rate: float, window: float):
        self._capacity = capacity
        self._refill_rate = refill_rate
        self._window = window

        self._tokens: float = 0.0
        self._last_tick: float = 0.0

        # Pending: dict[request_id -> (priority, submit_time, request_id)]
        self._pending: dict = {}

        # Grant history: list of (grant_time, request_id)
        self._granted: list = []

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def add_request(self, request_id: str, priority: int, now: float) -> None:
        """Enqueue a pending request; raises ValueError if already pending."""
        if request_id in self._pending:
            raise ValueError(
                f"Request '{request_id}' is already pending."
            )
        self._pending[request_id] = (priority, now, request_id)

    def tick(self, now: float) -> list:
        """
        Advance time, refill tokens, grant pending requests.
        Returns list of granted request_ids.
        """
        if now < self._last_tick:
            raise ValueError(
                f"tick() called with now={now} < last_tick={self._last_tick}"
            )

        # Refill tokens
        elapsed = now - self._last_tick
        self._tokens = min(
            float(self._capacity),
            self._tokens + self._refill_rate * elapsed,
        )
        self._last_tick = now

        available = math.floor(self._tokens)

        # BUG: sort key omits request_id as the final tiebreaker.
        # When two requests share both priority and submit_time, Python's
        # sort is stable but the iteration order of self._pending.values()
        # is insertion order — which is not the same as lexicographic order.
        sorted_requests = sorted(
            self._pending.values(),
            key=lambda entry: (-entry[0], entry[1]),   # missing entry[2]
        )

        granted = []
        for priority, submit_time, request_id in sorted_requests:
            if available <= 0:
                break
            granted.append(request_id)
            self._tokens -= 1.0
            available -= 1
            del self._pending[request_id]
            self._granted.append((now, request_id))

        return granted

    def cancel(self, request_id: str) -> bool:
        """Cancel a pending request; returns True if found, False otherwise."""
        if request_id in self._pending:
            del self._pending[request_id]
            return True
        return False

    def get_granted_count(self, now: float) -> int:
        """
        Count grants in the half-open window (now - window, now].
        """
        cutoff = now - self._window
        count = 0
        for grant_time, _ in self._granted:
            if cutoff < grant_time <= now:
                count += 1
        return count

    def pending_count(self) -> int:
        """Return the number of currently pending requests."""
        return len(self._pending)
