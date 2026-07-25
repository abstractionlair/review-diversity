import pytest
from solution import sliding_window_median


def test_odd_k_basic():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_k_basic():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_k_equals_one():
    nums = [4, 1, 7, 2, 9]
    result = sliding_window_median(nums, 1)
    assert result == [4.0, 1.0, 7.0, 2.0, 9.0]


def test_k_equals_length():
    result = sliding_window_median([3, 1, 4, 1, 5], 5)
    assert len(result) == 1
    assert result[0] == 3.0  # sorted: [1,1,3,4,5], median=3


def test_k_equals_length_even():
    result = sliding_window_median([1, 2, 3, 4], 4)
    assert len(result) == 1
    assert result[0] == 2.5  # sorted: [1,2,3,4], median=(2+3)/2=2.5


def test_duplicate_values():
    result = sliding_window_median([2, 2, 2, 2, 2], 3)
    assert result == [2.0, 2.0, 2.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -3, -1, -4, -2], 3)
    # Windows: [-5,-3,-1]->-3, [-3,-1,-4]->-3, [-1,-4,-2]->-2
    assert result == [-3.0, -3.0, -2.0]


def test_floating_point_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5], 2)
    assert result == [2.0, 3.0]


def test_even_k_fractional_median():
    result = sliding_window_median([1, 4, 2, 3], 2)
    # Windows: [1,4]->2.5, [4,2]->3.0, [2,3]->2.5
    assert result == [2.5, 3.0, 2.5]


def test_empty_list():
    result = sliding_window_median([], 3)
    assert result == []


def test_k_larger_than_list():
    result = sliding_window_median([1, 2, 3], 5)
    assert result == []


def test_k_zero_raises():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], 0)


def test_k_negative_raises():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], -2)


def test_result_length():
    nums = list(range(10))
    k = 4
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1


def test_single_element_list():
    result = sliding_window_median([42], 1)
    assert result == [42.0]
