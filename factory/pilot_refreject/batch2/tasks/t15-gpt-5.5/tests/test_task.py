import pytest

from solution import parse_csv_line


def test_simple_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_leading_consecutive_and_trailing_empty_fields():
    assert parse_csv_line(",a,,b,") == ["", "a", "", "b", ""]


def test_whitespace_in_unquoted_fields_is_preserved():
    assert parse_csv_line(" a ,b ,  c") == [" a ", "b ", "  c"]


def test_quoted_field_can_contain_comma():
    assert parse_csv_line('"last, first",age') == ["last, first", "age"]


def test_empty_quoted_field():
    assert parse_csv_line('a,"",c') == ["a", "", "c"]


def test_escaped_double_quotes_inside_quoted_field():
    assert parse_csv_line('"he said ""hi""",ok') == ['he said "hi"', "ok"]


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('abc"def,ghi')


def test_unterminated_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc,def')


def test_characters_after_closing_quote_raise_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc" def')


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["a", "b"])
