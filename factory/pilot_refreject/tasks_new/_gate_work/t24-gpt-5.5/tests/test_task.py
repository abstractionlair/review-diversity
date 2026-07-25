import pytest

from solution import parse_duration


def test_parses_compact_multiple_units():
    assert parse_duration("1h30m") == 5400


def test_parses_whitespace_between_components_and_within_components():
    assert parse_duration("  2 d   4 h  5 m 6 s  ") == 187506


def test_components_may_appear_in_any_order():
    assert parse_duration("30s2h1d") == 93630


def test_zero_values_are_allowed_and_can_total_zero():
    assert parse_duration("0d0h0m0s") == 0


def test_empty_or_whitespace_only_string_raises_value_error():
    with pytest.raises(ValueError):
        parse_duration("")
    with pytest.raises(ValueError):
        parse_duration("   \t\n  ")


def test_duplicate_units_raise_value_error():
    with pytest.raises(ValueError):
        parse_duration("1h2h")


def test_missing_number_or_unit_raises_value_error():
    invalid_inputs = ["h", "1", "1h30", "1h m", "1h 2"]
    for value in invalid_inputs:
        with pytest.raises(ValueError):
            parse_duration(value)


def test_signed_decimal_or_split_numbers_raise_value_error():
    invalid_inputs = ["-1h", "+1h", "1.5h", "1 0s"]
    for value in invalid_inputs:
        with pytest.raises(ValueError):
            parse_duration(value)


def test_invalid_units_or_separators_raise_value_error():
    invalid_inputs = ["1H", "1w", "1h,30m", "1h;30m"]
    for value in invalid_inputs:
        with pytest.raises(ValueError):
            parse_duration(value)


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_duration(123)
