import pytest
from solution import sliding_window_minimum


def test_basic_window_of_three():
    assert sliding_window_minimum([3, 1, 2, 5, 4], 3) == [1, 1, 2]


def test_basic_window_of_two():
    assert sliding_window_minimum([5, 3, 1, 2, 4], 2) == [3, 1, 1, 2]


def test_window_equals_list_length():
    assert sliding_window_minimum([4, 2, 7, 1, 5], 5) == [1]


def test_window_size_one():
    nums = [3, 1, 4, 1, 5, 9, 2, 6]
    assert sliding_window_minimum(nums, 1) == nums


def test_window_larger_than_list():
    assert sliding_window_minimum([1, 2, 3], 5) == []


def test_empty_input():
    assert sliding_window_minimum([], 3) == []


def test_empty_input_k_one():
    assert sliding_window_minimum([], 1) == []


def test_negative_numbers():
    assert sliding_window_minimum([-3, -1, -4, -1, -5, -9, -2, -6], 3) == [
        -4, -4, -5, -9, -9, -9
    ]


def test_duplicate_values():
    assert sliding_window_minimum([2, 2, 2, 2, 2], 3) == [2, 2, 2]


def test_single_element_list():
    assert sliding_window_minimum([7], 1) == [7]


def test_invalid_k_zero():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_minimum([1, 2, 3], 0)


def test_invalid_k_negative():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_minimum([1, 2, 3], -2)


def test_monotonically_increasing():
    # min of each window is always the first element
    nums = [1, 2, 3, 4, 5]
    assert sliding_window_minimum(nums, 3) == [1, 2, 3]


def test_monotonically_decreasing():
    # min of each window is always the last element
    nums = [5, 4, 3, 2, 1]
    assert sliding_window_minimum(nums, 3) == [3, 2, 1]


def test_mixed_negative_and_positive():
    assert sliding_window_minimum([-1, 3, -2, 5, 0], 2) == [-1, -2, -2, -2]
