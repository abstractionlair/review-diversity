import pytest
from solution import sliding_window_median


def test_odd_k_basic():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_k_basic():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_equals_list_length_odd():
    result = sliding_window_median([3, 1, 2], 3)
    assert result == [2.0]


def test_window_equals_list_length_even():
    result = sliding_window_median([1, 2, 3, 4], 4)
    assert result == [2.5]


def test_window_size_one():
    result = sliding_window_median([5, -2, 0, 7], 1)
    assert result == [5.0, -2.0, 0.0, 7.0]


def test_empty_list():
    result = sliding_window_median([], 1)
    assert result == []


def test_single_element_list():
    result = sliding_window_median([42], 1)
    assert result == [42.0]


def test_duplicates():
    result = sliding_window_median([3, 3, 3, 3], 2)
    assert result == [3.0, 3.0, 3.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -1, -3, -2, -4], 3)
    # windows: [-5,-1,-3]->-3, [-1,-3,-2]->-2, [-3,-2,-4]->-3
    assert result == [-3.0, -2.0, -3.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5], 2)
    assert result == [2.0, 3.0]


def test_all_same_elements():
    result = sliding_window_median([7, 7, 7, 7, 7], 3)
    assert result == [7.0, 7.0, 7.0]


def test_return_type_is_float():
    result = sliding_window_median([1, 2, 3], 3)
    assert len(result) == 1
    assert isinstance(result[0], float)


def test_invalid_k_zero():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 0)


def test_invalid_k_negative():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], -1)


def test_invalid_k_too_large():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 5)
