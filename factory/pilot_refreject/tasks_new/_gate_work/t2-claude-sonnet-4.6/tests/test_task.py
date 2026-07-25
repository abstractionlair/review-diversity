import pytest
from solution import sliding_window_median


def test_odd_window_basic():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_window_basic():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_window_size_one():
    result = sliding_window_median([4, 1, 7, 2], 1)
    assert result == [4.0, 1.0, 7.0, 2.0]


def test_window_equals_list_length_odd():
    result = sliding_window_median([3, 1, 2], 3)
    assert len(result) == 1
    assert result == [2.0]


def test_window_equals_list_length_even():
    result = sliding_window_median([1, 2, 3, 4], 4)
    assert len(result) == 1
    assert result == [2.5]


def test_all_identical_elements():
    result = sliding_window_median([7, 7, 7, 7, 7], 3)
    assert result == [7.0, 7.0, 7.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -3, -1, -4, -2], 3)
    # Windows: [-5,-3,-1]->-3, [-3,-1,-4]->-3, [-1,-4,-2]->-2
    assert result == [-3.0, -3.0, -2.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5], 2)
    # Windows: [1.5,2.5]->2.0, [2.5,3.5]->3.0
    assert result == [2.0, 3.0]


def test_duplicate_values():
    result = sliding_window_median([1, 1, 1, 2, 2], 3)
    # Windows: [1,1,1]->1, [1,1,2]->1, [1,2,2]->2
    assert result == [1.0, 1.0, 2.0]


def test_result_elements_are_floats():
    result = sliding_window_median([1, 2, 3], 3)
    assert len(result) == 1
    assert isinstance(result[0], float)


def test_empty_list_returns_empty():
    result = sliding_window_median([], 1)
    assert result == []


def test_invalid_k_zero():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 0)


def test_invalid_k_negative():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], -1)


def test_invalid_k_exceeds_length():
    with pytest.raises(ValueError):
        sliding_window_median([1, 2, 3], 4)


def test_even_window_larger():
    result = sliding_window_median([2, 4, 6, 8, 10], 4)
    # Windows: [2,4,6,8]->5.0, [4,6,8,10]->7.0
    assert result == [5.0, 7.0]
