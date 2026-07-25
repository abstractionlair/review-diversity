import math
from typing import Optional


class RateLimiter:
    """
    A sliding-window token bucket rate limiter with a priority queue of
    pending requests.

    Tokens refill at `refill_rate` tokens/second, capped at `capacity`.
    Pending requests are granted in priority order (higher = first), with
    ties broken by submission time then lexicographic request_id.
    `get_granted_count` counts grants in the half-open window (now-window, now].
    """

    def __init__(self, capacity: int, refill_rate: float, window: float):
        self._capacity = capacity
        self._refill_rate = refill_rate
        self._window = window

        self._tokens: float = 0.0          # current token count
        self._last_tick: float = 0.0       # time of last tick

        # Pending requests: dict[request_id -> (priority, submit_time, request_id)]
        # We store as a dict for O(1) lookup during cancel/duplicate-check.
        self._pending: dict[str, tuple[int, float, str]] = {}

        # Grant history: list of (grant_time, request_id) sorted by grant_time
        self._granted: list[tuple[float, str]] = []

    # ------------------------------------------------------------------ #
    #  Public API                                                          #
    # ------------------------------------------------------------------ #

    def add_request(self, request_id: str, priority: int, now: float) -> None:
        """Enqueue a pending request."""
        if request_id in self._pending:
            raise ValueError(
                f"Request '{request_id}' is already pending."
            )
        # Store (priority, submit_time, request_id) for sort key construction
        self._pending[request_id] = (priority, now, request_id)

    def tick(self, now: float) -> list[str]:
        """
        Advance time to `now`, refill tokens, and grant pending requests
        in priority order.  Returns list of granted request_ids.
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

        # Determine how many grants we can make (floor of current tokens)
        available = math.floor(self._tokens)

        # Build sorted list of pending requests:
        # sort key: (-priority, submit_time, request_id)
        # — highest priority first, then earliest submit time, then lex id
        sorted_requests = sorted(
            self._pending.values(),
            key=lambda entry: (-entry[0], entry[1], entry[2]),
        )

        granted: list[str] = []
        for priority, submit_time, request_id in sorted_requests:
            if available <= 0:
                break
            # Grant this request
            granted.append(request_id)
            self._tokens -= 1.0
            available -= 1
            del self._pending[request_id]
            self._granted.append((now, request_id))

        return granted

    def cancel(self, request_id: str) -> bool:
        """
        Cancel a pending request.
        Returns True if found and removed, False otherwise.
        """
        if request_id in self._pending:
            del self._pending[request_id]
            return True
        return False

    def get_granted_count(self, now: float) -> int:
        """
        Return the number of requests granted in the half-open window
        (now - window, now].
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
