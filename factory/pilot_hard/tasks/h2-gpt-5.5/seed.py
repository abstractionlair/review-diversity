class TimedLRUCache:
    """A timed least-recently-used cache with simple operation counters."""

    def __init__(self, capacity, ttl=None):
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")
        if ttl is not None:
            if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or ttl <= 0:
                raise ValueError("ttl must be None or a positive number")

        self._capacity = capacity
        self._ttl = ttl
        self._entries = {}
        self._last_now = None
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._expirations = 0

    def put(self, key, value, *, now):
        now = self._accept_now(now)
        self._purge_expired(now)

        if key in self._entries:
            self._entries[key][0] = value
            self._entries[key][1] = now
        else:
            self._entries[key] = [value, now]

        self._evict_to_capacity()

    def get(self, key, default=None, *, now):
        now = self._accept_now(now)
        self._purge_expired(now)

        if key not in self._entries:
            self._misses += 1
            return default

        value, written_at = self._entries[key]
        del self._entries[key]
        self._entries[key] = [value, written_at]
        self._hits += 1
        return value

    def peek(self, key, default=None, *, now):
        now = self._accept_now(now)
        self._purge_expired(now)

        if key not in self._entries:
            return default

        return self._entries[key][0]

    def pop_lru(self, *, now):
        now = self._accept_now(now)
        self._purge_expired(now)

        if not self._entries:
            return None

        oldest_key = next(iter(self._entries))
        value = self._entries[oldest_key][0]
        del self._entries[oldest_key]
        return (oldest_key, value)

    def items(self, *, now, most_recent=False):
        now = self._accept_now(now)
        self._purge_expired(now)

        result = []
        for key, entry in self._entries.items():
            result.append((key, entry[0]))

        if most_recent:
            result.reverse()

        return result

    def stats(self):
        return {
            "hits": self._hits,
            "misses": self._misses,
            "evictions": self._evictions,
            "expirations": self._expirations,
        }

    def clear(self):
        self._entries.clear()
        self._last_now = None
        self._hits = 0
        self._misses = 0
        self._evictions = 0
        self._expirations = 0

    def _accept_now(self, now):
        if isinstance(now, bool) or not isinstance(now, (int, float)):
            raise TypeError("now must be numeric")
        if self._last_now is not None and now < self._last_now:
            raise ValueError("now must be monotonic")
        self._last_now = now
        return now

    def _is_expired(self, written_at, now):
        if self._ttl is None:
            return False
        return written_at + self._ttl <= now

    def _purge_expired(self, now):
        if self._ttl is None:
            return

        expired = []
        for key, entry in self._entries.items():
            if self._is_expired(entry[1], now):
                expired.append(key)

        for key in expired:
            if key in self._entries:
                del self._entries[key]
                self._expirations += 1

    def _evict_to_capacity(self):
        while len(self._entries) > self._capacity:
            oldest_key = next(iter(self._entries))
            del self._entries[oldest_key]
            self._evictions += 1
