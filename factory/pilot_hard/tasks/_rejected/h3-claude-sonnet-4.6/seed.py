import heapq


class RateLimiter:
    """
    Token bucket rate limiter with a priority-ordered request queue.
    Clients receive tokens over time at a fixed refill rate up to a capacity.
    Requests that cannot be immediately served are queued by priority,
    with arrival order as a tie-breaker.
    """

    def __init__(self, capacity: int, refill_rate: float):
        self.capacity = capacity
        self.refill_rate = refill_rate

        self._buckets: dict[str, float] = {}
        self._last_update: dict[str, float] = {}

        self._queue: list[list] = []
        self._arrival_counter: int = 0

    def _refill(self, client: str, timestamp: float) -> None:
        """Update a client's bucket for elapsed time since last update."""
        last = self._last_update[client]
        elapsed = timestamp - last
        if elapsed > 0:
            self._buckets[client] = min(
                self.capacity,
                self._buckets[client] + self.refill_rate * elapsed
            )
        self._last_update[client] = timestamp

    def _ensure_client(self, client: str, timestamp: float) -> None:
        """Register a new client with a full bucket."""
        if client not in self._buckets:
            self._buckets[client] = float(self.capacity)
            self._last_update[client] = timestamp

    def request(self, client: str, tokens: int, priority: int, timestamp: float) -> bool:
        """
        Attempt to consume tokens for a client at the given timestamp.
        Returns True if tokens were available and consumed, False if queued.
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
        Refill all client buckets to the given timestamp, then process the
        pending queue. Requests are served in priority order (lowest priority
        number first, ties broken by arrival order). Returns a list of
        (client, tokens) tuples for each request served.
        """
        # Refill all known clients up to the flush timestamp
        for client in list(self._buckets.keys()):
            self._refill(client, timestamp)

        served = []

        # Process queue: pop in priority order, serve if possible, skip otherwise.
        # Collect unserviceable requests and re-add them at the end.
        unserviceable = []
        made_progress = True

        while made_progress and self._queue:
            made_progress = False
            skipped = []

            while self._queue:
                entry = heapq.heappop(self._queue)
                priority, arrival, client, tokens = entry

                if self._buckets[client] >= tokens:
                    self._buckets[client] -= tokens
                    served.append((client, tokens))
                    made_progress = True
                    break
                else:
                    skipped.append(entry)

            for entry in skipped:
                heapq.heappush(self._queue, entry)

        return served

    def queue_snapshot(self) -> list[tuple[int, int, str, int]]:
        """
        Return the pending queue as a sorted list of
        (priority, arrival_order, client, tokens) tuples.
        """
        items = sorted(self._queue, key=lambda x: (x[0], x[1]))
        return [(item[0], item[1], item[2], item[3]) for item in items]

    def bucket_level(self, client: str) -> float:
        """Return the current stored token level for a client (0.0 if unknown)."""
        return self._buckets.get(client, 0.0)
