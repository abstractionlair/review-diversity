import pytest
from solution import sliding_window_median


def test_basic_odd_window():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_basic_even_window():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_equals_list_length_odd():
    result = sliding_window_median([3, 1, 2], 3)
    assert result == [2.0]


def test_window_equals_list_length_even():
    result = sliding_window_median([1, 2, 3, 4], 4)
    assert result == [2.5]


def test_window_size_one():
    result = sliding_window_median([4, 1, 7, 2], 1)
    assert result == [4.0, 1.0, 7.0, 2.0]


def test_single_element_list():
    result = sliding_window_median([5], 1)
    assert result == [5.0]


def test_result_length():
    nums = [1, 2, 3, 4, 5, 6, 7]
    k = 3
    result = sliding_window_median(nums, k)
    assert len(result) == len(nums) - k + 1


def test_duplicate_values():
    result = sliding_window_median([2, 2, 2, 2, 2], 3)
    assert result == [2.0, 2.0, 2.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -1, -3, -2, -4], 3)
    # windows: [-5,-1,-3]->-3.0, [-1,-3,-2]->-2.0, [-3,-2,-4]->-3.0
    assert result == [-3.0, -2.0, -3.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5, 4.5], 2)
    assert result == [2.0, 3.0, 4.0]


def test_all_identical_elements():
    result = sliding_window_median([7, 7, 7, 7], 2)
    assert result == [7.0, 7.0, 7.0]


def test_result_values_are_floats():
    result = sliding_window_median([1, 2, 3], 3)
    assert all(isinstance(v, float) for v in result)


def test_invalid_k_zero():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], 0)


def test_invalid_k_negative():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], -1)


def test_k_exceeds_length():
    with pytest.raises(ValueError, match="k must not exceed the length of nums"):
        sliding_window_median([1, 2, 3], 5)


def test_empty_nums():
    with pytest.raises(ValueError, match="k must not exceed the length of nums"):
        sliding_window_median([], 1)
