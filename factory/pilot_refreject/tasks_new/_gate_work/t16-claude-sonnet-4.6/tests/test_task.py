import pytest
from solution import sliding_window_median


def test_normal_odd_window():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_window_size():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_equals_array_length():
    result = sliding_window_median([3, 1, 2], 3)
    assert result == [2.0]


def test_window_size_one():
    result = sliding_window_median([1, 5, 3], 1)
    assert result == [1.0, 5.0, 3.0]


def test_single_element_list():
    result = sliding_window_median([42], 1)
    assert result == [42.0]


def test_all_identical_elements():
    result = sliding_window_median([5, 5, 5, 5], 2)
    assert result == [5.0, 5.0, 5.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -1, -3, -2], 3)
    # Windows: [-5,-1,-3] -> sorted [-5,-3,-1] median=-3
    #          [-1,-3,-2] -> sorted [-3,-2,-1] median=-2
    assert result == [-3.0, -2.0]


def test_empty_list():
    result = sliding_window_median([], 1)
    assert result == []


def test_k_larger_than_list():
    result = sliding_window_median([1, 2, 3], 5)
    assert result == []


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5], 2)
    assert result == [2.0, 3.0]


def test_even_window_with_ties():
    result = sliding_window_median([2, 2, 2, 2], 4)
    assert result == [2.0]


def test_duplicates_in_window():
    result = sliding_window_median([1, 3, 3, 3, 5], 3)
    # Windows: [1,3,3]->3.0, [3,3,3]->3.0, [3,3,5]->3.0
    assert result == [3.0, 3.0, 3.0]


def test_invalid_k_zero():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], 0)


def test_invalid_k_negative():
    with pytest.raises(ValueError, match="k must be a positive integer"):
        sliding_window_median([1, 2, 3], -1)


def test_invalid_nums_not_list():
    with pytest.raises(TypeError, match="nums must be a list"):
        sliding_window_median((1, 2, 3), 2)
