import pytest

from solution import parse_csv_line


def test_empty_line_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_unquoted_fields_and_empty_fields_from_commas():
    assert parse_csv_line(",a,,b,") == ["", "a", "", "b", ""]


def test_whitespace_is_preserved_in_unquoted_fields():
    assert parse_csv_line("  a  , b ,") == ["  a  ", " b ", ""]


def test_quoted_field_may_contain_commas():
    assert parse_csv_line('"a,b,c",tail') == ["a,b,c", "tail"]


def test_quoted_field_uses_doubled_quotes_for_literal_quotes():
    assert parse_csv_line('"He said ""hi""",ok') == ['He said "hi"', "ok"]


def test_mixed_quoted_unquoted_and_empty_quoted_fields():
    assert parse_csv_line('alpha,"",beta,"gamma"') == ["alpha", "", "beta", "gamma"]


def test_quote_inside_unquoted_field_is_invalid():
    with pytest.raises(ValueError):
        parse_csv_line('ab"cd,ef')


def test_characters_after_closing_quote_are_invalid():
    with pytest.raises(ValueError):
        parse_csv_line('"abc" def')


def test_unclosed_quoted_field_is_invalid():
    with pytest.raises(ValueError):
        parse_csv_line('one,"two,three')


def test_line_terminators_are_invalid():
    with pytest.raises(ValueError):
        parse_csv_line("a,b\nc")


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["a", "b"])
