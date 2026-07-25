import pytest

from solution import parse_duration


def test_single_seconds_component():
    assert parse_duration("45s") == 45


def test_full_unit_names_and_total_sum():
    assert parse_duration("1 week 2 days 3 hours 4 minutes 5 seconds") == 788645


def test_compact_components_without_separating_whitespace():
    assert parse_duration("1h30m15s") == 5415


def test_optional_whitespace_between_quantity_and_unit():
    assert parse_duration("1 h 30 m") == 5400


def test_repeated_units_are_summed():
    assert parse_duration("1h 30m 30m") == 7200


def test_zero_and_leading_zero_quantities():
    assert parse_duration("0s 007sec 0002m") == 127


def test_leading_and_trailing_whitespace_ignored():
    assert parse_duration("\t 2 days  \n") == 172800


def test_empty_or_whitespace_only_string_raises_value_error():
    with pytest.raises(ValueError):
        parse_duration("   \n\t")


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_duration(123)


def test_missing_unit_raises_value_error():
    with pytest.raises(ValueError):
        parse_duration("10")


def test_missing_quantity_raises_value_error():
    with pytest.raises(ValueError):
        parse_duration("hours")


def test_unknown_unit_raises_value_error():
    with pytest.raises(ValueError):
        parse_duration("3months")


def test_sign_or_decimal_quantity_raises_value_error():
    with pytest.raises(ValueError):
        parse_duration("-1h")
    with pytest.raises(ValueError):
        parse_duration("1.5h")


def test_units_are_case_sensitive():
    with pytest.raises(ValueError):
        parse_duration("1H")


def test_unexpected_trailing_characters_raise_value_error():
    with pytest.raises(ValueError):
        parse_duration("1hour!")
