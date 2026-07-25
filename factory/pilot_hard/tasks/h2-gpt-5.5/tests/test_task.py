import pytest

from solution import TimedLRUCache


def test_constructor_rejects_invalid_capacity_and_ttl():
    for capacity in (0, -1, 1.5, True):
        with pytest.raises(ValueError):
            TimedLRUCache(capacity)

    for ttl in (0, -2, True):
        with pytest.raises(ValueError):
            TimedLRUCache(2, ttl=ttl)


def test_time_validation_and_backward_time_do_not_mutate_state():
    cache = TimedLRUCache(2)

    with pytest.raises(TypeError):
        cache.put("bad", "value", now="0")

    cache.put("a", 1, now=10)

    with pytest.raises(ValueError):
        cache.get("a", now=9)

    assert cache.get("a", now=10) == 1
    assert cache.stats() == {
        "hits": 1,
        "misses": 0,
        "evictions": 0,
        "expirations": 0,
    }


def test_basic_put_get_peek_and_items_order():
    cache = TimedLRUCache(3)

    cache.put("a", 1, now=0)
    cache.put("b", 2, now=1)

    assert cache.get("a", now=2) == 1
    assert cache.peek("b", now=3) == 2

    cache.put("c", 3, now=4)

    assert cache.items(now=5) == [("b", 2), ("a", 1), ("c", 3)]
    assert cache.items(now=5, most_recent=True) == [("c", 3), ("a", 1), ("b", 2)]


def test_capacity_eviction_uses_get_recency():
    cache = TimedLRUCache(2)

    cache.put("a", "A", now=0)
    cache.put("b", "B", now=1)
    assert cache.get("a", now=2) == "A"

    cache.put("c", "C", now=3)

    assert cache.items(now=4) == [("a", "A"), ("c", "C")]
    assert cache.get("b", default="missing", now=5) == "missing"
    assert cache.stats()["evictions"] == 1


def test_put_existing_refreshes_recency_before_capacity_eviction():
    cache = TimedLRUCache(2)

    cache.put("a", "old", now=0)
    cache.put("b", "B", now=1)
    cache.put("a", "new", now=2)
    cache.put("c", "C", now=3)

    assert cache.items(now=4) == [("a", "new"), ("c", "C")]
    assert cache.get("b", default=None, now=5) is None
    assert cache.stats()["evictions"] == 1


def test_overwrite_existing_when_full_does_not_evict_until_new_key_added():
    cache = TimedLRUCache(2)

    cache.put("a", 1, now=0)
    cache.put("b", 2, now=1)
    cache.put("a", 10, now=2)

    assert cache.items(now=3) == [("b", 2), ("a", 10)]

    cache.put("c", 3, now=4)

    assert cache.items(now=5) == [("a", 10), ("c", 3)]
    assert cache.stats()["evictions"] == 1


def test_peek_does_not_refresh_recency_before_capacity_eviction():
    cache = TimedLRUCache(2)

    cache.put("a", "A", now=0)
    cache.put("b", "B", now=1)

    assert cache.peek("a", now=2) == "A"

    cache.put("c", "C", now=3)

    assert cache.items(now=4) == [("b", "B"), ("c", "C")]
    assert cache.peek("a", default="gone", now=5) == "gone"
    assert cache.stats()["evictions"] == 1


def test_ttl_expiration_boundary_get_default_and_stats():
    cache = TimedLRUCache(2, ttl=5)

    cache.put("a", "A", now=0)

    assert cache.get("a", default="missing", now=4.999) == "A"
    assert cache.get("a", default="missing", now=5) == "missing"

    assert cache.stats() == {
        "hits": 1,
        "misses": 1,
        "evictions": 0,
        "expirations": 1,
    }


def test_expiration_purge_happens_before_capacity_eviction():
    cache = TimedLRUCache(2, ttl=10)

    cache.put("a", "A", now=0)
    cache.put("b", "B", now=3)
    cache.put("c", "C", now=10)

    assert cache.items(now=10) == [("b", "B"), ("c", "C")]
    assert cache.stats()["expirations"] == 1
    assert cache.stats()["evictions"] == 0


def test_pop_lru_after_get_and_expiration():
    cache = TimedLRUCache(3, ttl=5)

    cache.put("a", "A", now=0)
    cache.put("b", "B", now=1)
    cache.put("c", "C", now=2)
    assert cache.get("a", now=3) == "A"

    assert cache.pop_lru(now=6) == ("c", "C")
    assert cache.pop_lru(now=6) is None

    assert cache.stats()["expirations"] == 2
    assert cache.stats()["hits"] == 1


def test_items_does_not_change_recency_and_pop_uses_same_order():
    cache = TimedLRUCache(4)

    cache.put("a", 1, now=0)
    cache.put("b", 2, now=1)
    cache.put("c", 3, now=2)
    assert cache.get("a", now=3) == 1

    assert cache.items(now=4) == [("b", 2), ("c", 3), ("a", 1)]
    assert cache.items(now=5, most_recent=True) == [("a", 1), ("c", 3), ("b", 2)]
    assert cache.pop_lru(now=6) == ("b", 2)
    assert cache.items(now=7) == [("c", 3), ("a", 1)]


def test_get_absent_counts_miss_but_peek_absent_does_not():
    cache = TimedLRUCache(1)

    assert cache.get("x", default="D", now=0) == "D"
    assert cache.peek("y", default="P", now=1) == "P"

    assert cache.stats() == {
        "hits": 0,
        "misses": 1,
        "evictions": 0,
        "expirations": 0,
    }


def test_put_of_expired_existing_key_counts_expiration_and_resets_ttl():
    cache = TimedLRUCache(2, ttl=5)

    cache.put("a", "old", now=0)
    cache.put("a", "new", now=5)

    assert cache.get("a", now=9) == "new"
    assert cache.get("a", default="expired", now=10) == "expired"

    assert cache.stats() == {
        "hits": 1,
        "misses": 1,
        "evictions": 0,
        "expirations": 2,
    }


def test_stats_returns_copy_and_clear_resets_stats_entries_and_time():
    cache = TimedLRUCache(2)

    cache.put("a", 1, now=5)
    assert cache.get("a", now=6) == 1
    assert cache.get("z", default=None, now=7) is None

    reported = cache.stats()
    reported["hits"] = 1000

    assert cache.stats()["hits"] == 1

    cache.clear()

    assert cache.stats() == {
        "hits": 0,
        "misses": 0,
        "evictions": 0,
        "expirations": 0,
    }

    cache.put("b", 2, now=0)
    assert cache.get("b", now=0) == 2
