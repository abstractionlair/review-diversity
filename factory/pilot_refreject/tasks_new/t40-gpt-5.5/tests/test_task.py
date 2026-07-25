import pytest

from solution import parse_duration


def test_single_unit_conversions():
    assert parse_duration("2d") == 172800
    assert parse_duration("3h") == 10800
    assert parse_duration("4m") == 240
    assert parse_duration("5s") == 5


def test_combines_adjacent_components():
    assert parse_duration("1h30m") == 5400


def test_combines_all_units_in_order():
    assert parse_duration("2d3h4m5s") == 183845


def test_allows_ascii_whitespace_between_and_around_components():
    assert parse_duration(" \t1d\n 2h  3m\t4s ") == 93784


def test_allows_leading_zeroes():
    assert parse_duration("001h0002m00003s") == 3723


def test_zero_duration_is_valid():
    assert parse_duration("0s") == 0
    assert parse_duration("0d0h0m0s") == 0


def test_rejects_empty_or_whitespace_only_string():
    with pytest.raises(ValueError):
        parse_duration("")
    with pytest.raises(ValueError):
        parse_duration("   \t\n")


def test_rejects_missing_number_or_unit():
    with pytest.raises(ValueError):
        parse_duration("h")
    with pytest.raises(ValueError):
        parse_duration("10")


def test_rejects_whitespace_inside_component():
    with pytest.raises(ValueError):
        parse_duration("1 h")


def test_rejects_duplicate_units():
    with pytest.raises(ValueError):
        parse_duration("1h2h")


def test_rejects_units_out_of_order():
    with pytest.raises(ValueError):
        parse_duration("30m1h")


def test_rejects_invalid_number_or_unit_syntax():
    with pytest.raises(ValueError):
        parse_duration("+1h")
    with pytest.raises(ValueError):
        parse_duration("-1h")
    with pytest.raises(ValueError):
        parse_duration("1.5h")
    with pytest.raises(ValueError):
        parse_duration("1H")


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        parse_duration(3600)
