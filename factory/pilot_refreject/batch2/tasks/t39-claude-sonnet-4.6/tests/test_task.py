import pytest
from solution import sliding_window_median


def test_odd_window_standard():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_window_simple():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_equals_array_length_odd():
    # median of [1, 2, 3, 4, 5] is 3.0
    result = sliding_window_median([1, 2, 3, 4, 5], 5)
    assert result == [3.0]


def test_window_equals_array_length_even():
    # median of [1, 2, 3, 4] is (2+3)/2 = 2.5
    result = sliding_window_median([1, 2, 3, 4], 4)
    assert result == [2.5]


def test_window_size_one():
    result = sliding_window_median([4, 1, 7, 2], 1)
    assert result == [4.0, 1.0, 7.0, 2.0]


def test_single_element_array():
    result = sliding_window_median([5], 1)
    assert result == [5.0]


def test_all_identical_elements():
    result = sliding_window_median([3, 3, 3, 3, 3], 3)
    assert result == [3.0, 3.0, 3.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -3, -1, -4, -2], 3)
    # windows: [-5,-3,-1]->-3.0, [-3,-1,-4]->-3.0, [-1,-4,-2]->-2.0
    assert result == [-3.0, -3.0, -2.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5, 4.5], 2)
    assert result == [2.0, 3.0, 4.0]


def test_duplicates():
    result = sliding_window_median([2, 2, 2, 4, 6], 3)
    # windows: [2,2,2]->2.0, [2,2,4]->2.0, [2,4,6]->4.0
    assert result == [2.0, 2.0, 4.0]


def test_result_type_is_float():
    result = sliding_window_median([1, 2, 3], 3)
    assert len(result) == 1
    assert isinstance(result[0], float)


def test_error_empty_list():
    with pytest.raises(ValueError):
        sliding_window_median([], 1)


def test_error_k_zero():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 0)


def test_error_k_negative():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], -1)


def test_error_k_greater_than_length():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 5)
