import pytest
from solution import sliding_window_median


def test_basic_odd_window():
    # Window size 3, odd: median is middle element
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_basic_even_window():
    # Window size 2, even: median is average of two middle elements
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_equals_array_length_odd():
    # k == len(nums), odd length
    result = sliding_window_median([3, 1, 2], 3)
    assert len(result) == 1
    assert result[0] == 2.0


def test_window_equals_array_length_even():
    # k == len(nums), even length
    result = sliding_window_median([4, 1, 3, 2], 4)
    assert len(result) == 1
    assert result[0] == 2.5


def test_window_size_one():
    # k == 1: each element is its own median
    nums = [5, -3, 0, 2.5, 7]
    result = sliding_window_median(nums, 1)
    assert result == [5.0, -3.0, 0.0, 2.5, 7.0]


def test_empty_input():
    # Empty list returns empty list regardless of k
    assert sliding_window_median([], 1) == []
    assert sliding_window_median([], 5) == []


def test_duplicate_values():
    # Duplicates count separately
    result = sliding_window_median([2, 2, 2, 2, 2], 3)
    assert result == [2.0, 2.0, 2.0]


def test_duplicates_even_window():
    result = sliding_window_median([1, 1, 2, 2], 2)
    assert result == [1.0, 1.5, 2.0]


def test_negative_and_float_values():
    result = sliding_window_median([-3.5, -1.0, 0.0, 2.5], 2)
    assert result == [-2.25, -0.5, 1.25]


def test_result_length():
    nums = list(range(10))
    k = 4
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1


def test_invalid_k_zero():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 0)


def test_invalid_k_negative():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], -1)


def test_invalid_k_too_large():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 4)


def test_single_element_array():
    result = sliding_window_median([42], 1)
    assert result == [42.0]


def test_even_window_whole_number_median():
    # Even window where average is a whole number
    result = sliding_window_median([1, 3, 5, 7], 2)
    assert result == [2.0, 4.0, 6.0]
