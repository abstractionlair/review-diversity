import pytest
from solution import sliding_window_minimum


def test_normal_case():
    """Basic sliding window minimum over a mixed array."""
    result = sliding_window_minimum([3, 1, 2, 5, 4, 6], 3)
    assert result == [1, 1, 2, 4]


def test_window_equals_array_length():
    """When k == len(arr), result is a single-element list with the overall min."""
    result = sliding_window_minimum([4, 2, 7, 1, 9], 5)
    assert result == [1]


def test_window_size_one():
    """When k == 1, output equals input."""
    arr = [5, 3, 8, 1, 4]
    result = sliding_window_minimum(arr, 1)
    assert result == [5, 3, 8, 1, 4]


def test_empty_array():
    """Empty array always returns empty list."""
    result = sliding_window_minimum([], 3)
    assert result == []


def test_k_greater_than_array_length():
    """When k > len(arr) and arr is non-empty, return empty list."""
    result = sliding_window_minimum([1, 2, 3], 5)
    assert result == []


def test_duplicate_values():
    """Windows with duplicate values return correct minimum."""
    result = sliding_window_minimum([2, 2, 2, 2, 2], 3)
    assert result == [2, 2, 2]


def test_negative_numbers():
    """Array with negative integers is handled correctly."""
    result = sliding_window_minimum([-1, -3, 2, -2, 5], 2)
    assert result == [-3, -3, -2, -2]


def test_all_identical_elements():
    """All-identical array returns that value for every window."""
    result = sliding_window_minimum([7, 7, 7, 7], 2)
    assert result == [7, 7, 7]


def test_single_element_array():
    """Single-element array with k=1 returns list with that element."""
    result = sliding_window_minimum([42], 1)
    assert result == [42]


def test_decreasing_array():
    """Monotonically decreasing array: minimum is always the last element in the window."""
    result = sliding_window_minimum([9, 7, 5, 3, 1], 3)
    assert result == [5, 3, 1]


def test_invalid_k_zero():
    """k=0 raises ValueError with correct message."""
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_minimum([1, 2, 3], 0)


def test_invalid_k_negative():
    """Negative k raises ValueError with correct message."""
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_minimum([1, 2, 3], -5)


def test_window_size_two():
    """Window of size 2 on a longer array."""
    result = sliding_window_minimum([4, 3, 5, 2, 8, 1], 2)
    assert result == [3, 3, 2, 2, 1]


def test_mixed_positive_negative():
    """Array mixing positive and negative values."""
    result = sliding_window_minimum([-5, 0, 3, -2, 4, -1], 3)
    assert result == [-5, -2, -2, -2]
