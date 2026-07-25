import pytest
from solution import sliding_window_median


def test_basic_odd_window():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_basic_even_window():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_size_equals_array_length_odd():
    result = sliding_window_median([3, 1, 2], 3)
    assert len(result) == 1
    assert result[0] == 2.0


def test_window_size_equals_array_length_even():
    result = sliding_window_median([4, 1, 3, 2], 4)
    assert len(result) == 1
    assert result[0] == 2.5


def test_window_size_one():
    result = sliding_window_median([5, -3, 0, 7], 1)
    assert result == [5.0, -3.0, 0.0, 7.0]


def test_empty_input():
    result = sliding_window_median([], 3)
    assert result == []


def test_window_larger_than_array():
    result = sliding_window_median([1, 2], 5)
    assert result == []


def test_all_identical_elements():
    result = sliding_window_median([7, 7, 7, 7, 7], 3)
    assert result == [7.0, 7.0, 7.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -1, -3, -2, -4], 3)
    # windows: [-5,-1,-3]->sorted[-5,-3,-1]->median -3
    #          [-1,-3,-2]->sorted[-3,-2,-1]->median -2
    #          [-3,-2,-4]->sorted[-4,-3,-2]->median -3
    assert result == [-3.0, -2.0, -3.0]


def test_duplicate_values():
    result = sliding_window_median([2, 2, 2, 3, 3], 3)
    # windows: [2,2,2]->2, [2,2,3]->2, [2,3,3]->3
    assert result == [2.0, 2.0, 3.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5], 2)
    assert result == [2.0, 3.0]


def test_window_size_two():
    result = sliding_window_median([10, 20, 30, 40], 2)
    assert result == [15.0, 25.0, 35.0]


def test_result_length():
    nums = list(range(10))
    k = 4
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1


def test_invalid_k_raises_value_error():
    with pytest.raises(ValueError, match="k must be at least 1"):
        sliding_window_median([1, 2, 3], 0)


def test_invalid_nums_raises_type_error():
    with pytest.raises(TypeError, match="nums must be a list"):
        sliding_window_median((1, 2, 3), 2)
