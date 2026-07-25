import pytest

from solution import parse_csv_line


def test_parses_simple_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_consecutive_leading_and_trailing_commas_create_empty_fields():
    assert parse_csv_line(",a,,b,") == ["", "a", "", "b", ""]


def test_preserves_whitespace_in_unquoted_fields():
    assert parse_csv_line(" a ,b , c") == [" a ", "b ", " c"]


def test_quoted_fields_can_contain_commas():
    assert parse_csv_line('"last, first",age,"city, state"') == [
        "last, first",
        "age",
        "city, state",
    ]


def test_empty_quoted_field_is_empty_string():
    assert parse_csv_line('a,"",b') == ["a", "", "b"]


def test_escaped_double_quotes_inside_quoted_field():
    assert parse_csv_line('"He said ""hi""",ok') == ['He said "hi"', "ok"]


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(123)


def test_unterminated_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('a,"unterminated')


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('ab"cd,ef')


def test_character_after_closing_quote_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc"x,def')
