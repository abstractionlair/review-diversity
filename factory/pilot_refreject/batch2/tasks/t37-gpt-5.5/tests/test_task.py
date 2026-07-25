import pytest

from solution import sliding_window_max


def test_returns_maximum_for_each_standard_window():
    assert sliding_window_max([1, 3, 2, 5, 4], 3) == [3, 5, 5]


def test_k_one_returns_all_values_in_order():
    assert sliding_window_max([4, 1, 7, 3], 1) == [4, 1, 7, 3]


def test_k_equal_to_length_returns_single_global_maximum():
    assert sliding_window_max([2, 9, 1, 5], 4) == [9]


def test_k_greater_than_length_returns_empty_list():
    assert sliding_window_max([2, 9, 1], 5) == []


def test_empty_nums_with_positive_k_returns_empty_list():
    assert sliding_window_max([], 3) == []


def test_duplicate_maximum_values_are_preserved_in_output():
    assert sliding_window_max([5, 5, 1, 5, 5], 2) == [5, 5, 5, 5]


def test_negative_values_are_compared_correctly():
    assert sliding_window_max([-8, -3, -6, -2, -5], 2) == [-3, -3, -2, -2]


def test_zero_k_raises_value_error():
    with pytest.raises(ValueError):
        sliding_window_max([1, 2, 3], 0)


def test_negative_k_raises_value_error():
    with pytest.raises(ValueError):
        sliding_window_max([1, 2, 3], -1)


@pytest.mark.parametrize("invalid_k", [2.0, "2", None, True, False])
def test_non_integer_or_bool_k_raises_type_error(invalid_k):
    with pytest.raises(TypeError):
        sliding_window_max([1, 2, 3], invalid_k)
