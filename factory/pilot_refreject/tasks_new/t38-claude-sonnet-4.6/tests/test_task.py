import pytest
from solution import sliding_window_median


def test_odd_window_basic():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_window_basic():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_equals_list_length_odd():
    result = sliding_window_median([3, 1, 2], 3)
    assert result == [2.0]


def test_window_equals_list_length_even():
    result = sliding_window_median([4, 1, 3, 2], 4)
    assert result == [2.5]


def test_window_size_one():
    result = sliding_window_median([7, 2, 5], 1)
    assert result == [7.0, 2.0, 5.0]


def test_single_element_list():
    result = sliding_window_median([42], 1)
    assert result == [42.0]


def test_all_elements_identical():
    result = sliding_window_median([5, 5, 5, 5, 5], 3)
    assert result == [5.0, 5.0, 5.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -3, -1, -4, -2], 3)
    assert result == [-3.0, -3.0, -2.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5, 4.5], 2)
    assert result == [2.0, 3.0, 4.0]


def test_duplicates_in_window():
    result = sliding_window_median([1, 1, 1, 2, 2], 3)
    assert result == [1.0, 1.0, 2.0]


def test_result_values_are_floats():
    result = sliding_window_median([1, 2, 3, 4, 5], 3)
    for val in result:
        assert isinstance(val, float)


def test_k_larger_than_list_raises():
    with pytest.raises(ValueError, match="k must be between 1 and len\\(nums\\)"):
        sliding_window_median([1, 2, 3], 5)


def test_k_less_than_one_raises():
    with pytest.raises(ValueError, match="k must be between 1 and len\\(nums\\)"):
        sliding_window_median([1, 2, 3], 0)


def test_empty_list_raises():
    with pytest.raises(ValueError, match="k must be between 1 and len\\(nums\\)"):
        sliding_window_median([], 1)


def test_mixed_negative_positive():
    result = sliding_window_median([-2, 0, 3, -1, 4], 3)
    assert result == [0.0, 0.0, 3.0]
