# Task: `TimedLRUCache`

Implement a stateful Python class named `TimedLRUCache` in `solution.py`.

The cache combines three behaviors that must work together:

1. Least-recently-used ordering.
2. Optional time-to-live expiration.
3. Capacity eviction and operation statistics.

The tests import the class exactly as:

```python
from solution import TimedLRUCache
```

## Class and method signatures

```python
class TimedLRUCache:
    def __init__(self, capacity, ttl=None):
        ...

    def put(self, key, value, *, now):
        ...

    def get(self, key, default=None, *, now):
        ...

    def peek(self, key, default=None, *, now):
        ...

    def pop_lru(self, *, now):
        ...

    def items(self, *, now, most_recent=False):
        ...

    def stats(self):
        ...

    def clear(self):
        ...
```

## Constructor

`TimedLRUCache(capacity, ttl=None)`

- `capacity` is the maximum number of unexpired entries the cache may hold.
- `capacity` must be an `int` greater than zero.
- `bool` is not accepted as a capacity even though `bool` is a subclass of `int`.
- Invalid capacity raises `ValueError`.
- `ttl` is either `None` or a positive `int`/`float`.
- `bool`, zero, and negative TTL values are invalid.
- Invalid TTL raises `ValueError`.
- If `ttl is None`, entries never expire due to age.

## Time handling

Every public method that accepts `now` must validate it before mutating state:

- `now` must be an `int` or `float`.
- `bool` is not accepted as a valid time.
- Non-numeric `now` values raise `TypeError`.
- Time is monotonic per cache instance.
- A call with `now` earlier than any previously accepted `now` for that cache raises `ValueError`.
- Equal timestamps are allowed.
- Calls that fail time validation must not change cache contents, statistics, or the last accepted timestamp.

The methods that accept `now` are:

- `put`
- `get`
- `peek`
- `pop_lru`
- `items`

## Expiration rules

If `ttl` is not `None`, an entry written at time `t` expires when:

```python
t + ttl <= now
```

So expiration is inclusive at the boundary.

Expiration is checked at the start of every method that accepts `now`, after time validation and before that method performs its main action.

When expiration is checked, all expired entries currently in the cache are removed, not only the key being accessed.

Each expired entry removed this way increments the `"expirations"` statistic exactly once.

A successful `get` updates LRU recency but does not extend the entry's expiration time.

A successful `peek` does not update recency and does not extend expiration time.

A `put` of an unexpired existing key replaces its value, resets its write time to `now`, and makes it the most recently used entry.

A `put` of a key that is already expired at `now` first removes/counts the expired old entry, then inserts a fresh entry.

## LRU and capacity rules

The cache maintains entries from least recently used to most recently used.

Operations affect recency as follows:

- `put` of a new key inserts it as most recently used.
- `put` of an existing unexpired key updates it and makes it most recently used.
- Successful `get` makes the key most recently used.
- Failed `get` does not change recency except for any expiration purge performed first.
- `peek` never changes recency.
- `items` never changes recency.
- `pop_lru` removes the current least recently used unexpired entry.

After `put` finishes inserting/updating an entry, if the cache exceeds capacity, remove least-recently-used entries until the size is within capacity.

Each removal caused by capacity overflow increments the `"evictions"` statistic.

Capacity evictions, `pop_lru`, `clear`, and overwriting an existing key do not increment `"expirations"` unless expired entries were purged at the beginning of the operation.

`pop_lru(*, now)`:

- Purges expired entries first.
- If an unexpired entry remains, removes and returns `(key, value)` for the least recently used entry.
- If no unexpired entry remains, returns `None`.
- `pop_lru` removals are not counted as capacity evictions.

## Method return values

`put(key, value, *, now) -> None`

- Inserts or updates an entry as described above.

`get(key, default=None, *, now) -> object`

- Purges expired entries first.
- If `key` exists after purging, increments `"hits"`, makes the key most recently used, and returns the stored value.
- Otherwise increments `"misses"` and returns `default`.

`peek(key, default=None, *, now) -> object`

- Purges expired entries first.
- If `key` exists after purging, returns the stored value without changing recency.
- Otherwise returns `default`.
- `peek` does not change `"hits"` or `"misses"`.

`pop_lru(*, now) -> tuple | None`

- Described above.

`items(*, now, most_recent=False) -> list`

- Purges expired entries first.
- Returns a list of `(key, value)` pairs.
- By default, order is least recently used to most recently used.
- If `most_recent=True`, order is most recently used to least recently used.
- Calling `items` does not change recency.

`stats() -> dict`

- Returns a new dictionary with exactly these keys:

```python
{
    "hits": int,
    "misses": int,
    "evictions": int,
    "expirations": int,
}
```

- Mutating the returned dictionary must not affect the cache's internal counters.
- `stats()` does not purge expired entries because it has no `now` argument.

`clear() -> None`

- Removes all cached entries.
- Resets all statistics to zero.
- Resets the monotonic time tracker, so a later operation may use any valid `now`.
