import pytest
from solution import sliding_window_median


def test_basic_odd_window():
    result = sliding_window_median([1, 3, 2, 5, 4], 3)
    assert result == [2.0, 3.0, 4.0]


def test_basic_even_window():
    result = sliding_window_median([1, 3, 2, 5, 4], 2)
    assert result == [2.0, 2.5, 3.5, 4.5]


def test_window_equals_array_length_odd():
    result = sliding_window_median([3, 1, 2], 3)
    assert result == [2.0]


def test_window_equals_array_length_even():
    result = sliding_window_median([4, 1, 3, 2], 4)
    assert result == [2.5]


def test_window_size_one():
    result = sliding_window_median([5, 3, 8, 1], 1)
    assert result == [5.0, 3.0, 8.0, 1.0]


def test_duplicate_values():
    result = sliding_window_median([2, 2, 2, 2], 3)
    assert result == [2.0, 2.0]


def test_negative_numbers():
    result = sliding_window_median([-3, -1, -2, -5, -4], 3)
    assert result == [-2.0, -2.0, -4.0]


def test_even_window_non_integer_median():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_single_element_list():
    result = sliding_window_median([7], 1)
    assert result == [7.0]


def test_all_negative_values():
    result = sliding_window_median([-10, -20, -30, -40], 2)
    assert result == [-15.0, -25.0, -35.0]


def test_floating_point_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5], 2)
    assert result == [2.0, 3.0]


def test_empty_input_returns_empty():
    result = sliding_window_median([], 3)
    assert result == []


def test_k_less_than_1_raises():
    with pytest.raises(ValueError, match="k must be at least 1"):
        sliding_window_median([1, 2, 3], 0)


def test_k_negative_raises():
    with pytest.raises(ValueError, match="k must be at least 1"):
        sliding_window_median([1, 2, 3], -1)


def test_k_exceeds_length_raises():
    with pytest.raises(ValueError, match="k must not exceed the length of nums"):
        sliding_window_median([1, 2, 3], 5)
