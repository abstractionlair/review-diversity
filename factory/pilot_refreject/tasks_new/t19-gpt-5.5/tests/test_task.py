import pytest

from solution import parse_duration


def test_parses_single_units():
    assert parse_duration("1d") == 86400
    assert parse_duration("1h") == 3600
    assert parse_duration("1m") == 60
    assert parse_duration("1s") == 1


def test_parses_combined_compact_duration():
    assert parse_duration("2d3h4m5s") == 2 * 86400 + 3 * 3600 + 4 * 60 + 5


def test_parses_whitespace_and_leading_zeroes():
    assert parse_duration(" \t001 h   02 m\n003 s ") == 3600 + 2 * 60 + 3


def test_zero_components_are_allowed():
    assert parse_duration("0d 0h 0m 0s") == 0


def test_rejects_empty_or_whitespace_only_strings():
    with pytest.raises(ValueError):
        parse_duration("")
    with pytest.raises(ValueError):
        parse_duration("   \t\n  ")


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        parse_duration(123)


def test_rejects_missing_number_or_missing_unit():
    for text in ["h", "1", "1h m", "1h 30"]:
        with pytest.raises(ValueError):
            parse_duration(text)


def test_rejects_signed_and_decimal_numbers():
    for text in ["+1h", "-1h", "1.5h"]:
        with pytest.raises(ValueError):
            parse_duration(text)


def test_rejects_units_out_of_order():
    for text in ["1m 1h", "1s 1m", "1h 1d"]:
        with pytest.raises(ValueError):
            parse_duration(text)


def test_rejects_repeated_units():
    for text in ["1h 2h", "1d 2d", "1m2m"]:
        with pytest.raises(ValueError):
            parse_duration(text)


def test_rejects_unknown_or_uppercase_units():
    for text in ["1w", "1H", "1h!"]:
        with pytest.raises(ValueError):
            parse_duration(text)
