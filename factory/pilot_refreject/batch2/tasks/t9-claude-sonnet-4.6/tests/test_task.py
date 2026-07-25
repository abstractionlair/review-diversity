import pytest
from solution import sliding_window_median


def test_basic_odd_window():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_basic_even_window():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_output_length():
    nums = [1, 2, 3, 4, 5]
    k = 3
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1


def test_window_size_one():
    nums = [4, 1, 7, 2, 9]
    result = sliding_window_median(nums, 1)
    assert result == [4.0, 1.0, 7.0, 2.0, 9.0]


def test_window_size_equals_list_length_odd():
    nums = [3, 1, 2]
    result = sliding_window_median(nums, 3)
    assert result == [2.0]


def test_window_size_equals_list_length_even():
    nums = [4, 1, 3, 2]
    result = sliding_window_median(nums, 4)
    assert result == [2.5]


def test_single_element_list():
    result = sliding_window_median([5], 1)
    assert result == [5.0]


def test_duplicate_values():
    result = sliding_window_median([2, 2, 2, 2, 2], 3)
    assert result == [2.0, 2.0, 2.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -1, -3, -2, -4], 3)
    assert result == [-3.0, -2.0, -3.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5, 4.5], 2)
    assert result == [2.0, 3.0, 4.0]


def test_k_larger_than_list_raises():
    with pytest.raises(ValueError, match="k must be between 1 and len\\(nums\\) inclusive"):
        sliding_window_median([1, 2, 3], 5)


def test_k_zero_raises():
    with pytest.raises(ValueError, match="k must be between 1 and len\\(nums\\) inclusive"):
        sliding_window_median([1, 2, 3], 0)


def test_k_negative_raises():
    with pytest.raises(ValueError, match="k must be between 1 and len\\(nums\\) inclusive"):
        sliding_window_median([1, 2, 3], -1)


def test_empty_list_raises():
    with pytest.raises(ValueError, match="k must be between 1 and len\\(nums\\) inclusive"):
        sliding_window_median([], 1)


def test_even_window_average_is_float():
    result = sliding_window_median([1, 3], 2)
    assert result == [2.0]
    assert isinstance(result[0], float)
