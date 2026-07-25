import pytest
from solution import sliding_window_median


def test_basic_odd_window():
    # Window size 3 over a simple array
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1, -1, -1, 3, 5, 6]


def test_basic_even_window():
    # Window size 2: median is average of two elements
    result = sliding_window_median([1, 3, 5, 7], 2)
    assert result == [2.0, 4.0, 6.0]


def test_window_size_equals_array_length_odd():
    # k == len(nums), odd count: middle element
    result = sliding_window_median([3, 1, 2], 3)
    assert result == [2]


def test_window_size_equals_array_length_even():
    # k == len(nums), even count: average of two middle elements
    result = sliding_window_median([4, 1, 3, 2], 4)
    # sorted: [1, 2, 3, 4] -> median = (2+3)/2 = 2.5
    assert result == [2.5]


def test_window_size_one():
    # Every element is its own median
    result = sliding_window_median([5, 3, 8, 1], 1)
    assert result == [5, 3, 8, 1]


def test_single_element_k1():
    result = sliding_window_median([42], 1)
    assert result == [42]


def test_duplicate_values():
    # Duplicates are treated as separate elements
    result = sliding_window_median([2, 2, 2, 2], 3)
    assert result == [2, 2]


def test_negative_numbers():
    result = sliding_window_median([-5, -1, -3, -2, -4], 3)
    # Windows: [-5,-1,-3]->-3, [-1,-3,-2]->-2, [-3,-2,-4]->-3
    assert result == [-3, -2, -3]


def test_floating_point_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5, 4.5], 2)
    assert result == [2.0, 3.0, 4.0]


def test_mixed_positive_negative():
    # Sorted window matters, not insertion order
    result = sliding_window_median([-3, 1, -1, 2, 0], 3)
    # Windows: [-3,1,-1]->sorted[-3,-1,1]->-1
    #          [1,-1,2]->sorted[-1,1,2]->1
    #          [-1,2,0]->sorted[-1,0,2]->0
    assert result == [-1, 1, 0]


def test_result_length():
    nums = [1, 2, 3, 4, 5, 6, 7]
    k = 4
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1


def test_k_less_than_1_raises():
    with pytest.raises(ValueError, match="k must be at least 1"):
        sliding_window_median([1, 2, 3], 0)


def test_k_negative_raises():
    with pytest.raises(ValueError, match="k must be at least 1"):
        sliding_window_median([1, 2, 3], -2)


def test_k_exceeds_length_raises():
    with pytest.raises(ValueError, match="k must not exceed the length of nums"):
        sliding_window_median([1, 2, 3], 5)


def test_even_window_large():
    # k=4 even window
    result = sliding_window_median([1, 2, 3, 4, 5, 6], 4)
    # Windows: [1,2,3,4]->2.5, [2,3,4,5]->3.5, [3,4,5,6]->4.5
    assert result == [2.5, 3.5, 4.5]
