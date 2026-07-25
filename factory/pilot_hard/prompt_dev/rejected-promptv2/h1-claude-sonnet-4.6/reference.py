import math
import heapq


class RateLimiter:
    """
    A time-windowed token bucket rate limiter with a priority-ordered request queue.

    Tokens refill at `refill_rate` per unit time, up to `capacity`.
    Refill uses floor arithmetic; `last_update_time` only advances when at least
    one whole token is added, preserving fractional accumulation across calls.
    """

    def __init__(self, capacity: int, refill_rate: float, current_time: float = 0.0):
        self._capacity = capacity
        self._refill_rate = refill_rate
        self._tokens = capacity          # start full
        self._last_update_time = current_time
        self._queue = []                 # min-heap of (priority, arrival_index, request_id)
        self._arrival_counter = 0        # monotonic counter for arrival ordering
        self._served = 0                 # total requests served

    # ── internal helpers ──────────────────────────────────────────────────────

    def _refill(self, current_time: float) -> None:
        """
        Refill tokens based on elapsed time since last update.
        Uses floor; advances last_update_time only when >= 1 whole token is added.
        """
        elapsed = current_time - self._last_update_time
        new_tokens_float = self._refill_rate * elapsed
        whole_tokens = math.floor(new_tokens_float)

        if whole_tokens >= 1:
            self._tokens = min(self._capacity, self._tokens + whole_tokens)
            self._last_update_time = current_time

    # ── public API ────────────────────────────────────────────────────────────

    def submit(self, request_id: str, priority: int, current_time: float) -> bool:
        """
        Try to serve a request immediately.
        Returns True (served) or False (enqueued).
        """
        self._refill(current_time)

        if self._tokens >= 1:
            self._tokens -= 1
            self._served += 1
            return True
        else:
            entry = (priority, self._arrival_counter, request_id)
            heapq.heappush(self._queue, entry)
            self._arrival_counter += 1
            return False

    def drain(self, n: int, current_time: float) -> list:
        """
        Serve up to n queued requests (highest priority first).
        Returns list of served request_ids.
        """
        self._refill(current_time)

        served_ids = []
        while n > 0 and self._queue and self._tokens >= 1:
            priority, arrival_idx, request_id = heapq.heappop(self._queue)
            self._tokens -= 1
            self._served += 1
            served_ids.append(request_id)
            n -= 1

        return served_ids

    def queue_snapshot(self) -> list:
        """
        Return sorted list of (priority, request_id) for all enqueued requests.
        Does not modify state.
        """
        # Sort a copy of the heap by (priority, arrival_index)
        sorted_entries = sorted(self._queue, key=lambda e: (e[0], e[1]))
        return [(priority, request_id) for priority, arrival_idx, request_id in sorted_entries]

    def status(self, current_time: float) -> dict:
        """
        Return current status after refilling for current_time.
        """
        self._refill(current_time)
        return {
            "tokens": self._tokens,
            "queued": len(self._queue),
            "served": self._served,
        }
