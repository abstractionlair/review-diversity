import pytest
from solution import sliding_window_median


def test_odd_window_basic():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
    assert result == [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]


def test_even_window_basic():
    result = sliding_window_median([1, 2, 3, 4], 2)
    assert result == [1.5, 2.5, 3.5]


def test_even_window_larger():
    result = sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 4)
    # windows: [1,3,-1,-3]->[sorted:-3,-1,1,3]->median=0.0
    #          [3,-1,-3,5]->[sorted:-3,-1,3,5]->median=1.0
    #          [-1,-3,5,3]->[sorted:-3,-1,3,5]->median=1.0
    #          [-3,5,3,6]->[sorted:-3,3,5,6]->median=4.0
    #          [5,3,6,7]->[sorted:3,5,6,7]->median=5.5
    assert result == [0.0, 1.0, 1.0, 4.0, 5.5]


def test_window_equals_full_array_odd():
    result = sliding_window_median([4, 1, 7, 2, 9], 5)
    assert result == [4.0]


def test_window_equals_full_array_even():
    result = sliding_window_median([4, 1, 7, 2], 4)
    # sorted: [1, 2, 4, 7] -> median = (2+4)/2 = 3.0
    assert result == [3.0]


def test_window_size_one():
    result = sliding_window_median([5, 3, 8, 1], 1)
    assert result == [5.0, 3.0, 8.0, 1.0]


def test_single_element_list():
    result = sliding_window_median([42], 1)
    assert result == [42.0]


def test_duplicate_values():
    result = sliding_window_median([2, 2, 2, 2, 2], 3)
    assert result == [2.0, 2.0, 2.0]


def test_duplicate_values_even_window():
    result = sliding_window_median([1, 1, 2, 2], 2)
    assert result == [1.0, 1.5, 2.0]


def test_negative_numbers():
    result = sliding_window_median([-5, -1, -3, -2, -4], 3)
    # windows: [-5,-1,-3]->sorted[-5,-3,-1]->median=-3.0
    #          [-1,-3,-2]->sorted[-3,-2,-1]->median=-2.0
    #          [-3,-2,-4]->sorted[-4,-3,-2]->median=-3.0
    assert result == [-3.0, -2.0, -3.0]


def test_float_inputs():
    result = sliding_window_median([1.5, 2.5, 3.5], 2)
    assert result == [2.0, 3.0]


def test_result_type_is_float():
    result = sliding_window_median([1, 2, 3], 3)
    assert len(result) == 1
    assert isinstance(result[0], float)


def test_invalid_k_zero():
    with pytest.raises(ValueError) as exc_info:
        sliding_window_median([1, 2, 3], 0)
    msg = str(exc_info.value).lower()
    assert "k" in msg
    assert "positive" in msg


def test_invalid_k_negative():
    with pytest.raises(ValueError) as exc_info:
        sliding_window_median([1, 2, 3], -1)
    msg = str(exc_info.value).lower()
    assert "k" in msg
    assert "positive" in msg


def test_invalid_k_exceeds_length():
    with pytest.raises(ValueError) as exc_info:
        sliding_window_median([1, 2, 3], 5)
    msg = str(exc_info.value).lower()
    assert "k" in msg
    assert "exceeds" in msg


def test_empty_nums_raises():
    with pytest.raises(ValueError) as exc_info:
        sliding_window_median([], 1)
    msg = str(exc_info.value).lower()
    assert "k" in msg
    assert "exceeds" in msg
