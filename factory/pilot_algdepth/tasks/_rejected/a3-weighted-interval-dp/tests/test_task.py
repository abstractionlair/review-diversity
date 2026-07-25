import time

import pytest

from solution import max_value_schedule


def test_empty_list_returns_zero():
    assert max_value_schedule([]) == 0


def test_single_positive_interval_returns_value():
    assert max_value_schedule([(10, 20, 17)]) == 17


def test_all_negative_intervals_can_all_be_skipped():
    intervals = [(-5, -1, -10), (0, 4, -2), (4, 5, -3)]
    assert max_value_schedule(intervals) == 0


def test_all_mutually_overlapping_selects_best_value():
    intervals = [
        (1, 10, 5),
        (2, 6, 7),
        (3, 4, 6),
        (4, 9, 3),
    ]
    assert max_value_schedule(intervals) == 7


def test_touching_intervals_are_compatible():
    intervals = [
        (0, 2, 5),
        (2, 5, 6),
        (5, 7, 4),
        (7, 9, 8),
    ]
    assert max_value_schedule(intervals) == 23


def test_unsorted_input_is_sorted_internally():
    intervals = [
        (4, 6, 8),
        (0, 2, 5),
        (6, 9, 9),
        (2, 4, 7),
    ]
    assert max_value_schedule(intervals) == 29


def test_duplicate_intervals_do_not_allow_overlapping_copies():
    intervals = [
        (1, 3, 5),
        (1, 3, 5),
        (3, 4, 7),
    ]
    assert max_value_schedule(intervals) == 12


def test_negative_values_are_skipped_when_harmful():
    intervals = [
        (0, 2, -5),
        (2, 4, 10),
        (4, 6, -1),
        (6, 7, 3),
    ]
    assert max_value_schedule(intervals) == 13


def test_global_optimum_not_simple_greedy_choice():
    intervals = [
        (0, 3, 5),
        (1, 4, 6),
        (3, 5, 5),
        (4, 6, 5),
        (5, 7, 5),
        (6, 9, 100),
        (7, 10, 5),
    ]
    assert max_value_schedule(intervals) == 111


@pytest.mark.parametrize(
    "bad_intervals",
    [
        [(1, 1, 5)],
        [(3, 2, 7)],
        [(0, 2, 4), (5, 5, 1)],
    ],
)
def test_invalid_interval_bounds_raise_value_error(bad_intervals):
    with pytest.raises(ValueError):
        max_value_schedule(bad_intervals)


def test_large_adversarial_input_meets_complexity_budget():
    n = 6000
    intervals = [(0, i + 1, (i % 7) - 3) for i in range(n)]

    start = time.perf_counter()
    result = max_value_schedule(intervals)
    elapsed = time.perf_counter() - start

    assert result == 3
    assert elapsed < 0.75, f"expected O(n log n)-scale runtime, took {elapsed:.3f}s"
