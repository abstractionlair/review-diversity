import pytest

from solution import parse_duration


def test_single_seconds_component():
    assert parse_duration("45s") == 45


def test_compact_mixed_units():
    assert parse_duration("1h30m15s") == 5415


def test_days_hours_minutes_with_whitespace():
    assert parse_duration("2 d\t4 h 5m") == 187500


def test_duplicate_units_are_summed():
    assert parse_duration("1h 30m 2h") == 12600


def test_zero_valued_components_are_valid():
    assert parse_duration("0d 0h 0m 0s") == 0


def test_leading_trailing_whitespace_and_leading_zeroes():
    assert parse_duration("\n  007m   3s ") == 423


@pytest.mark.parametrize("bad_text", ["", "   \t\n"])
def test_empty_or_whitespace_only_strings_raise_value_error(bad_text):
    with pytest.raises(ValueError):
        parse_duration(bad_text)


@pytest.mark.parametrize("bad_text", ["10m 5", "1h m"])
def test_incomplete_components_raise_value_error(bad_text):
    with pytest.raises(ValueError):
        parse_duration(bad_text)


@pytest.mark.parametrize("bad_text", ["1h -2m", "+3s", "1.5h"])
def test_signed_or_decimal_numbers_raise_value_error(bad_text):
    with pytest.raises(ValueError):
        parse_duration(bad_text)


@pytest.mark.parametrize("bad_text", ["1H", "2w", "3minutes"])
def test_unsupported_or_uppercase_units_raise_value_error(bad_text):
    with pytest.raises(ValueError):
        parse_duration(bad_text)


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_duration(123)
