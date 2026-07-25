import time

from solution import merge_intervals


def test_empty_list_returns_empty_list():
    assert merge_intervals([]) == []


def test_single_interval_is_returned():
    assert merge_intervals([(4, 9)]) == [(4, 9)]


def test_touching_endpoint_intervals_merge():
    intervals = [(1, 5), (5, 9)]
    assert merge_intervals(intervals) == [(1, 9)]


def test_overlapping_touching_chain_out_of_order():
    intervals = [(10, 12), (1, 4), (3, 8), (8, 10)]
    assert merge_intervals(intervals) == [(1, 12)]


def test_fully_nested_intervals_collapse_to_outer_interval():
    intervals = [(1, 10), (3, 4), (5, 7), (2, 9)]
    assert merge_intervals(intervals) == [(1, 10)]


def test_duplicate_intervals_do_not_duplicate_output():
    intervals = [(2, 6), (2, 6), (1, 3), (10, 12), (10, 12)]
    assert merge_intervals(intervals) == [(1, 6), (10, 12)]


def test_single_point_intervals_touching_and_disjoint():
    intervals = [(5, 5), (1, 3), (3, 5), (8, 8), (9, 10)]
    assert merge_intervals(intervals) == [(1, 5), (8, 8), (9, 10)]


def test_negative_coordinates_and_multiple_clusters():
    intervals = [(0, 2), (-5, -3), (-3, 0), (10, 12), (11, 15), (-10, -8)]
    assert merge_intervals(intervals) == [(-10, -8), (-5, 2), (10, 15)]


def test_bridge_interval_connects_two_clusters():
    intervals = [(1, 2), (4, 5), (10, 11), (2, 4)]
    assert merge_intervals(intervals) == [(1, 5), (10, 11)]


def test_same_start_different_ends_and_endpoint_singletons():
    intervals = [(1, 1), (1, 3), (3, 3), (6, 6), (6, 7), (7, 7)]
    assert merge_intervals(intervals) == [(1, 3), (6, 7)]


def test_reverse_order_disjoint_intervals_performance():
    n = 8000
    intervals = [(2 * i, 2 * i + 1) for i in range(n)][::-1]
    expected = [(2 * i, 2 * i + 1) for i in range(n)]

    start = time.perf_counter()
    result = merge_intervals(intervals)
    elapsed = time.perf_counter() - start

    assert result == expected
    assert elapsed < 1.5, f"merge_intervals took {elapsed:.3f}s, expected under 1.5s"
