import pytest
from solution import IntervalSet


def test_empty_initial_state():
    s = IntervalSet()
    assert s.intervals() == []
    assert s.total_length() == 0


def test_add_single_interval():
    s = IntervalSet()
    s.add(2, 5)
    assert s.intervals() == [(2, 5)]
    assert s.total_length() == 4


def test_add_same_interval_twice_idempotent():
    s = IntervalSet()
    s.add(1, 10)
    s.add(1, 10)
    assert s.intervals() == [(1, 10)]
    assert s.total_length() == 10


def test_overlapping_intervals_merged():
    s = IntervalSet()
    s.add(1, 5)
    s.add(3, 8)
    assert s.intervals() == [(1, 8)]
    assert s.total_length() == 8


def test_adjacent_intervals_merged():
    s = IntervalSet()
    s.add(1, 3)
    s.add(4, 6)
    assert s.intervals() == [(1, 6)]
    assert s.total_length() == 6


def test_non_adjacent_intervals_not_merged():
    s = IntervalSet()
    s.add(1, 3)
    s.add(5, 7)
    assert s.intervals() == [(1, 3), (5, 7)]
    assert s.total_length() == 6


def test_new_interval_spans_multiple_existing():
    s = IntervalSet()
    s.add(1, 2)
    s.add(5, 6)
    s.add(9, 10)
    s.add(1, 10)  # should merge all
    assert s.intervals() == [(1, 10)]
    assert s.total_length() == 10


def test_contained_interval_no_change():
    s = IntervalSet()
    s.add(1, 10)
    s.add(3, 7)
    assert s.intervals() == [(1, 10)]
    assert s.total_length() == 10


def test_contains_point():
    s = IntervalSet()
    s.add(1, 5)
    s.add(10, 15)
    assert s.contains_point(1) is True
    assert s.contains_point(5) is True
    assert s.contains_point(3) is True
    assert s.contains_point(6) is False
    assert s.contains_point(0) is False
    assert s.contains_point(10) is True
    assert s.contains_point(16) is False


def test_contains_interval_single_covers():
    s = IntervalSet()
    s.add(1, 10)
    assert s.contains_interval(3, 7) is True
    assert s.contains_interval(1, 10) is True


def test_contains_interval_not_covered_by_single():
    s = IntervalSet()
    s.add(1, 5)
    s.add(6, 10)
    # Even though [1,10] is fully covered by two intervals, no single one covers it
    assert s.contains_interval(1, 10) is False
    # But each sub-interval is covered by its own interval
    assert s.contains_interval(1, 5) is True
    assert s.contains_interval(6, 10) is True


def test_single_point_interval():
    s = IntervalSet()
    s.add(7, 7)
    assert s.intervals() == [(7, 7)]
    assert s.total_length() == 1
    assert s.contains_point(7) is True
    assert s.contains_point(6) is False
    assert s.contains_interval(7, 7) is True


def test_add_invalid_raises():
    s = IntervalSet()
    with pytest.raises(ValueError):
        s.add(5, 3)


def test_contains_interval_invalid_raises():
    s = IntervalSet()
    s.add(1, 10)
    with pytest.raises(ValueError):
        s.contains_interval(8, 4)


def test_intervals_sorted_order():
    s = IntervalSet()
    s.add(20, 25)
    s.add(1, 3)
    s.add(10, 12)
    result = s.intervals()
    assert result == [(1, 3), (10, 12), (20, 25)]
    los = [lo for lo, hi in result]
    assert los == sorted(los)
