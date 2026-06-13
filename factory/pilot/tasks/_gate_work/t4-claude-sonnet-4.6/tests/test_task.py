import pytest
from solution import sliding_window_median


def test_odd_window_basic():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_window_basic():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_equals_list_length_odd():
    result = sliding_window_median([3, 1, 2], 3)
    assert result == [2.0]


def test_window_equals_list_length_even():
    result = sliding_window_median([4, 1, 3, 2], 4)
    assert result == [2.5]


def test_window_size_one():
    result = sliding_window_median([7, 2, 5], 1)
    assert result == [7.0, 2.0, 5.0]


def test_empty_list():
    result = sliding_window_median([], 3)
    assert result == []


def test_single_element_k1():
    result = sliding_window_median([5], 1)
    assert result == [5.0]


def test_k_larger_than_list():
    result = sliding_window_median([1, 2], 5)
    assert result == []


def test_duplicate_values():
    result = sliding_window_median([2, 2, 2, 2, 2], 3)
    assert result == [2.0, 2.0, 2.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -1, -3, -2, -4], 3)
    expected = [sorted([-5, -1, -3])[1], sorted([-1, -3, -2])[1], sorted([-3, -2, -4])[1]]
    assert result == [float(e) for e in expected]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5, 4.5], 2)
    assert result == [2.0, 3.0, 4.0]


def test_result_length():
    nums = [1, 2, 3, 4, 5, 6]
    k = 3
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1


def test_all_results_are_float():
    result = sliding_window_median([1, 2, 3, 4, 5], 3)
    assert all(isinstance(v, float) for v in result)


def test_k_zero_raises_value_error():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], 0)


def test_k_negative_raises_value_error():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], -2)
