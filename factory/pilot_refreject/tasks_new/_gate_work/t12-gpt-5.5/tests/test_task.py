import pytest

from solution import parse_csv_line


def test_parses_simple_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_leading_consecutive_and_trailing_commas_create_empty_fields():
    assert parse_csv_line(",a,,") == ["", "a", "", ""]


def test_unquoted_spaces_are_preserved():
    assert parse_csv_line(" a ,b , c") == [" a ", "b ", " c"]


def test_quoted_field_can_contain_comma():
    assert parse_csv_line('"last, first",age') == ["last, first", "age"]


def test_escaped_double_quotes_inside_quoted_field():
    assert parse_csv_line('"a ""quoted"" word",""""') == ['a "quoted" word', '"']


def test_quoted_empty_field_is_allowed():
    assert parse_csv_line('"",x') == ["", "x"]


def test_unclosed_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc,def')


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('ab"cd,ef')


def test_character_after_closing_quote_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc" def')


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["a,b"])
