import pytest

from solution import normalize_int_ranges


def test_empty_or_whitespace_spec_returns_empty_list():
    assert normalize_int_ranges("") == []
    assert normalize_int_ranges("   \t\n  ") == []


def test_single_integers_are_sorted_as_singleton_ranges():
    assert normalize_int_ranges("5, 1, 3") == [(1, 1), (3, 3), (5, 5)]


def test_overlapping_and_adjacent_ranges_are_merged():
    assert normalize_int_ranges("1..3, 4, 8..10, 9..12") == [(1, 4), (8, 12)]


def test_negative_ranges_and_values_are_supported():
    assert normalize_int_ranges("-5..-3, -2, 0..1") == [(-5, -2), (0, 1)]


def test_duplicates_and_contained_ranges_are_merged():
    assert normalize_int_ranges("10..20, 12..15, 20, 21") == [(10, 21)]


def test_whitespace_is_allowed_around_delimiters():
    assert normalize_int_ranges("  2 .. 4 , 6 ") == [(2, 4), (6, 6)]


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        normalize_int_ranges(["1..3"])


@pytest.mark.parametrize("spec", [",1", "1,", "1,,2", "1,   ,2"])
def test_empty_comma_separated_items_raise_value_error(spec):
    with pytest.raises(ValueError):
        normalize_int_ranges(spec)


@pytest.mark.parametrize("spec", ["1-3", "a", "1..x", "+3"])
def test_malformed_items_raise_value_error(spec):
    with pytest.raises(ValueError):
        normalize_int_ranges(spec)


@pytest.mark.parametrize("spec", ["1 2", "- 3"])
def test_whitespace_inside_integer_raises_value_error(spec):
    with pytest.raises(ValueError):
        normalize_int_ranges(spec)


def test_descending_range_raises_value_error():
    with pytest.raises(ValueError):
        normalize_int_ranges("5..3")
