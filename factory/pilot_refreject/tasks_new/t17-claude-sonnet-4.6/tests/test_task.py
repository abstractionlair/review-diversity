import pytest
from solution import sliding_window_median


def test_k_equals_1_returns_each_element():
    result = sliding_window_median([3, 1, 2, 5, 4], 1)
    assert result == [3.0, 1.0, 2.0, 5.0, 4.0]


def test_k_equals_length_odd():
    result = sliding_window_median([3, 1, 4, 1, 5], 5)
    assert result == [3.0]


def test_k_equals_length_even():
    result = sliding_window_median([1, 3, 2, 4], 4)
    assert result == [2.5]


def test_odd_k_sliding():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_k_sliding():
    result = sliding_window_median([1, 2, 3, 4, 5, 6], 4)
    assert result == [2.5, 3.5, 4.5]


def test_result_length():
    nums = [10, 20, 30, 40, 50]
    k = 3
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1


def test_duplicates():
    result = sliding_window_median([2, 2, 2, 2, 2], 3)
    assert result == [2.0, 2.0, 2.0]


def test_all_identical_even_k():
    result = sliding_window_median([5, 5, 5, 5], 2)
    assert result == [5.0, 5.0, 5.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -3, -1, -4, -2], 3)
    assert result == [-3.0, -3.0, -2.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5, 4.5], 2)
    assert result == [2.0, 3.0, 4.0]


def test_single_element_k1():
    result = sliding_window_median([42], 1)
    assert result == [42.0]


def test_k_zero_raises_value_error():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], 0)


def test_k_negative_raises_value_error():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], -1)


def test_k_exceeds_length_raises_value_error():
    with pytest.raises(ValueError, match="k must not exceed the length of nums"):
        sliding_window_median([1, 2, 3], 5)


def test_empty_list_raises_value_error():
    with pytest.raises(ValueError, match="k must not exceed the length of nums"):
        sliding_window_median([], 1)
