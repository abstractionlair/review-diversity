import heapq
from typing import Optional


class RateLimiter:
    """
    Sliding-window token bucket rate limiter with a priority request queue.
    """

    def __init__(self, capacity: int, refill_rate: float):
        self.capacity = capacity
        self.refill_rate = refill_rate

        # client -> current token level (float)
        self._buckets: dict[str, float] = {}
        # client -> timestamp of last bucket update
        self._last_update: dict[str, float] = {}

        # pending queue: list of [priority, arrival_order, client, tokens]
        # maintained as a min-heap
        self._queue: list[list] = []
        self._arrival_counter: int = 0

    def _refill(self, client: str, timestamp: float) -> None:
        """Refill a single client's bucket up to timestamp, clamping to capacity."""
        last = self._last_update[client]
        elapsed = timestamp - last
        if elapsed > 0:
            self._buckets[client] = min(
                self.capacity,
                self._buckets[client] + self.refill_rate * elapsed
            )
        self._last_update[client] = timestamp

    def _ensure_client(self, client: str, timestamp: float) -> None:
        """Initialize a new client with a full bucket at the given timestamp."""
        if client not in self._buckets:
            self._buckets[client] = float(self.capacity)
            self._last_update[client] = timestamp

    def request(self, client: str, tokens: int, priority: int, timestamp: float) -> bool:
        """
        Attempt to serve `tokens` tokens for `client` at `timestamp`.
        Returns True if served immediately, False if queued.
        """
        self._ensure_client(client, timestamp)
        self._refill(client, timestamp)

        if self._buckets[client] >= tokens:
            self._buckets[client] -= tokens
            return True
        else:
            entry = [priority, self._arrival_counter, client, tokens]
            heapq.heappush(self._queue, entry)
            self._arrival_counter += 1
            return False

    def flush(self, timestamp: float) -> list[tuple[str, int]]:
        """
        Refill all clients to `timestamp`, then greedily serve queued requests
        in priority order, skipping unserviceable ones until a full pass
        finds nothing new to serve.
        Returns list of (client, tokens) for each served request, in order.
        """
        # Refill all known clients
        for client in list(self._buckets.keys()):
            self._refill(client, timestamp)

        served = []

        # Keep making passes until no progress
        while True:
            # Extract all items from the heap to do a full pass
            # We need to find the highest-priority serviceable request
            candidates = []
            while self._queue:
                candidates.append(heapq.heappop(self._queue))

            if not candidates:
                break

            served_this_pass = False
            remaining = []

            for entry in candidates:
                priority, arrival, client, tokens = entry
                if not served_this_pass and self._buckets[client] >= tokens:
                    # Serve this request
                    self._buckets[client] -= tokens
                    served.append((client, tokens))
                    served_this_pass = True
                else:
                    remaining.append(entry)

            # Put remaining back into the heap
            for entry in remaining:
                heapq.heappush(self._queue, entry)

            if not served_this_pass:
                break

        return served

    def queue_snapshot(self) -> list[tuple[int, int, str, int]]:
        """
        Return current queue as sorted list of (priority, arrival_order, client, tokens).
        Does not modify state.
        """
        # Sort the heap contents (heap is not fully sorted)
        items = sorted(self._queue, key=lambda x: (x[0], x[1]))
        return [(item[0], item[1], item[2], item[3]) for item in items]

    def bucket_level(self, client: str) -> float:
        """Return stored token level for client, or 0.0 if unknown."""
        return self._buckets.get(client, 0.0)
