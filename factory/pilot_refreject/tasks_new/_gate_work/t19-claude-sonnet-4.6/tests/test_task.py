import pytest
from solution import sliding_window_median


def test_basic_odd_window():
    # Window size 3, odd: median is middle element of sorted window
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_basic_even_window():
    # Window size 4, even: median is average of two middle elements
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 4)
    assert result == [1.0, 1.0, 2.0, 4.0, 5.5]


def test_window_equals_list_length_odd():
    # k == len(nums), odd length => single median
    result = sliding_window_median([3, 1, 2], 3)
    assert len(result) == 1
    assert result[0] == 2.0


def test_window_equals_list_length_even():
    # k == len(nums), even length => single median as average
    result = sliding_window_median([4, 1, 3, 2], 4)
    assert len(result) == 1
    assert result[0] == 2.5


def test_window_size_one():
    # k=1: every element is its own window
    nums = [5, -2, 0, 3.5, 7]
    result = sliding_window_median(nums, 1)
    assert result == [5.0, -2.0, 0.0, 3.5, 7.0]


def test_duplicates():
    # Duplicate values must be handled correctly
    result = sliding_window_median([2, 2, 2, 2, 2], 3)
    assert result == [2.0, 2.0, 2.0]


def test_duplicates_even_window():
    result = sliding_window_median([1, 2, 2, 3], 2)
    assert result == [1.5, 2.0, 2.5]


def test_negative_numbers():
    result = sliding_window_median([-5, -3, -1, -4, -2], 3)
    # Windows: [-5,-3,-1]->-3, [-3,-1,-4]->-3, [-1,-4,-2]->-2
    assert result == [-3.0, -3.0, -2.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5, 4.5], 2)
    assert result == [2.0, 3.0, 4.0]


def test_single_element_k1():
    result = sliding_window_median([42], 1)
    assert result == [42.0]


def test_empty_list_returns_empty():
    result = sliding_window_median([], 3)
    assert result == []


def test_empty_list_k_zero_returns_empty():
    # Empty list: return [] regardless of k
    result = sliding_window_median([], 0)
    assert result == []


def test_invalid_k_zero():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 0)


def test_invalid_k_negative():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], -1)


def test_invalid_k_greater_than_length():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 5)


def test_result_length():
    nums = list(range(10))
    k = 4
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1


def test_monotone_decreasing():
    result = sliding_window_median([9, 7, 5, 3, 1], 3)
    # Windows: [9,7,5]->7, [7,5,3]->5, [5,3,1]->3
    assert result == [7.0, 5.0, 3.0]
