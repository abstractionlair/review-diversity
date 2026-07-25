import pytest

from solution import parse_duration


def test_parses_single_seconds_component():
    assert parse_duration("45s") == 45


def test_parses_adjacent_mixed_components():
    assert parse_duration("1d2h3m4s") == 93784


def test_parses_components_without_whitespace_between_them():
    assert parse_duration("1h30m") == 5400


def test_allows_whitespace_around_numbers_units_and_components():
    assert parse_duration("  2 h   5 m  ") == 7500


def test_allows_zero_duration_component():
    assert parse_duration("0s") == 0


def test_repeated_units_are_summed():
    assert parse_duration("1m 2m 30s") == 180


@pytest.mark.parametrize("text", ["", "   \t\n  "])
def test_empty_or_whitespace_only_input_is_invalid(text):
    with pytest.raises(ValueError):
        parse_duration(text)


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_duration(123)


@pytest.mark.parametrize(
    "text",
    [
        "10",
        "h",
        "1w",
        "1H",
        "1hxyz",
        "1.5h",
        "-1h",
        "+1h",
        "1h 2",
    ],
)
def test_malformed_duration_strings_raise_value_error(text):
    with pytest.raises(ValueError):
        parse_duration(text)
