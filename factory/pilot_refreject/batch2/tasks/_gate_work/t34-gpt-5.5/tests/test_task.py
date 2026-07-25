import pytest

from solution import compress_ranges


def test_empty_iterable_returns_empty_string():
    assert compress_ranges([]) == ""


def test_single_value_returns_decimal_string():
    assert compress_ranges([42]) == "42"


def test_runs_of_three_or_more_are_compressed():
    assert compress_ranges([4, 5, 6, 7]) == "4-7"


def test_runs_of_exactly_two_are_not_compressed():
    assert compress_ranges([1, 2, 4, 5, 6]) == "1,2,4-6"


def test_unsorted_input_is_sorted():
    assert compress_ranges([10, 7, 9, 8]) == "7-10"


def test_duplicate_integers_are_ignored():
    assert compress_ranges([1, 1, 2, 2, 3, 4, 4]) == "1-4"


def test_negative_ranges_use_normal_decimal_formatting():
    assert compress_ranges([-3, -2, -1, 2]) == "-3--1,2"


def test_generator_input_is_supported():
    values = (x for x in [3, 1, 2, 10, 11])
    assert compress_ranges(values) == "1-3,10,11"


def test_non_iterable_input_raises_type_error():
    with pytest.raises(TypeError):
        compress_ranges(123)


def test_non_integer_item_raises_type_error():
    with pytest.raises(TypeError):
        compress_ranges([1, 2.0, 3])


def test_boolean_item_raises_type_error():
    with pytest.raises(TypeError):
        compress_ranges([1, True, 2])
