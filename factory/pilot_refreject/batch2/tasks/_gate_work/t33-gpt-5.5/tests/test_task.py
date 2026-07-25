import pytest

from solution import parse_duration


def test_parses_all_units_without_spaces():
    assert parse_duration("2d3h4m5s") == 2 * 86400 + 3 * 3600 + 4 * 60 + 5


def test_allows_leading_trailing_and_between_component_whitespace():
    assert parse_duration("  \t1h  30m\n") == 5400


def test_allows_skipped_units():
    assert parse_duration("2h5s") == 7205


def test_allows_zero_amounts():
    assert parse_duration("0d0h0m0s") == 0


@pytest.mark.parametrize("text", ["", "   \t\n"])
def test_rejects_empty_or_whitespace_only_input(text):
    with pytest.raises(ValueError):
        parse_duration(text)


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        parse_duration(123)


def test_rejects_whitespace_between_number_and_unit():
    with pytest.raises(ValueError):
        parse_duration("1 h")


def test_rejects_out_of_order_units():
    with pytest.raises(ValueError):
        parse_duration("30m1h")


def test_rejects_duplicate_units():
    with pytest.raises(ValueError):
        parse_duration("1h2h")


@pytest.mark.parametrize("text", ["-1h", "+1h", "1.5h", "h"])
def test_rejects_invalid_amount_syntax(text):
    with pytest.raises(ValueError):
        parse_duration(text)


@pytest.mark.parametrize("text", ["1H", "2w"])
def test_rejects_uppercase_or_unknown_units(text):
    with pytest.raises(ValueError):
        parse_duration(text)


@pytest.mark.parametrize("text", ["1h30", "1h!", "1m 20"])
def test_rejects_trailing_or_extra_characters(text):
    with pytest.raises(ValueError):
        parse_duration(text)
