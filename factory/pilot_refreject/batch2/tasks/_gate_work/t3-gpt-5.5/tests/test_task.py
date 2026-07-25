import pytest

from solution import parse_csv_line


def test_parses_basic_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_one_empty_field():
    assert parse_csv_line("") == [""]


def test_consecutive_and_trailing_commas_create_empty_fields():
    assert parse_csv_line("a,,b,") == ["a", "", "b", ""]


def test_preserves_whitespace_in_unquoted_fields():
    assert parse_csv_line(" a , b ") == [" a ", " b "]


def test_quoted_field_can_contain_comma():
    assert parse_csv_line('name,"last, first",age') == ["name", "last, first", "age"]


def test_quoted_field_decodes_escaped_double_quotes():
    assert parse_csv_line('"He said ""hello""",ok') == ['He said "hello"', "ok"]


def test_empty_quoted_field_is_allowed():
    assert parse_csv_line(',"",x') == ["", "", "x"]


def test_quoted_field_can_contain_newline():
    assert parse_csv_line('"line one\nline two",end') == ["line one\nline two", "end"]


def test_unclosed_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('a,"unterminated')


def test_double_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('ab"cd,ef')


def test_character_after_closing_quote_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc"def,ghi')


def test_quote_preceded_by_space_is_invalid_unquoted_quote():
    with pytest.raises(ValueError):
        parse_csv_line(' "abc",def')


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["a", "b"])
