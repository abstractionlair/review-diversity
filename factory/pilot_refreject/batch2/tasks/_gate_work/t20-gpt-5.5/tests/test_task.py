import pytest

from solution import parse_csv_line


def test_parses_simple_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_preserves_empty_fields_from_consecutive_and_trailing_commas():
    assert parse_csv_line("a,,b,") == ["a", "", "b", ""]


def test_quoted_field_can_contain_commas():
    assert parse_csv_line('one,"two,too",three') == ["one", "two,too", "three"]


def test_escaped_quotes_inside_quoted_field():
    assert parse_csv_line('"He said ""hello""",ok') == ['He said "hello"', "ok"]


def test_spaces_are_literal_and_not_stripped():
    assert parse_csv_line('  a  ," b ",c ') == ["  a  ", " b ", "c "]


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["a,b"])


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('ab"cd,ef')


def test_character_after_closing_quote_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc" def')


def test_unterminated_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('start,"unfinished')
