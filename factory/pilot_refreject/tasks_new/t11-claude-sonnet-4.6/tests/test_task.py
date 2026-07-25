import pytest
from solution import sliding_window_median


def test_odd_k_normal_case():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_k_normal_case():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_equals_array_length_odd():
    result = sliding_window_median([3, 1, 2], 3)
    assert result == [2.0]


def test_window_equals_array_length_even():
    result = sliding_window_median([1, 2, 3, 4], 4)
    assert result == [2.5]


def test_window_size_one():
    result = sliding_window_median([4, 2, 7, 1], 1)
    assert result == [4.0, 2.0, 7.0, 1.0]


def test_window_size_one_negative_numbers():
    result = sliding_window_median([-3, -1, -4], 1)
    assert result == [-3.0, -1.0, -4.0]


def test_single_element_list():
    result = sliding_window_median([42], 1)
    assert result == [42.0]


def test_even_k_duplicates():
    result = sliding_window_median([1, 1, 1, 1], 2)
    assert result == [1.0, 1.0, 1.0]


def test_odd_k_duplicates():
    result = sliding_window_median([3, 3, 3, 3, 3], 3)
    assert result == [3.0, 3.0, 3.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5], 2)
    assert result == [2.0, 3.0]


def test_all_negative_numbers():
    result = sliding_window_median([-5, -3, -1, -2, -4], 3)
    assert result == [-3.0, -2.0, -2.0]


def test_return_type_is_float():
    result = sliding_window_median([1, 2, 3], 3)
    assert len(result) == 1
    assert isinstance(result[0], float)


def test_k_greater_than_length_raises():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 5)


def test_k_zero_or_negative_raises():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 0)
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], -1)


def test_empty_list_raises():
    with pytest.raises(ValueError):
        sliding_window_median([], 1)
    with pytest.raises(ValueError):
        sliding_window_median([], 0)
