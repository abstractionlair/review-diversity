import pytest

from solution import parse_csv_line


def test_empty_line_returns_one_empty_field():
    assert parse_csv_line("") == [""]


def test_unquoted_fields_split_on_commas():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_fields_between_and_after_commas():
    assert parse_csv_line("a,,b,") == ["a", "", "b", ""]


def test_unquoted_fields_preserve_spaces_and_tabs():
    assert parse_csv_line(" a ,b\t,\t c ") == [" a ", "b\t", "\t c "]


def test_quoted_fields_allow_commas():
    assert parse_csv_line('"a,b,c",z') == ["a,b,c", "z"]


def test_quoted_fields_decode_escaped_quotes():
    assert parse_csv_line('"he said ""hi""",done') == ['he said "hi"', "done"]


def test_empty_quoted_field_is_empty_string():
    assert parse_csv_line('"",x') == ["", "x"]


def test_spaces_and_tabs_after_closing_quote_are_ignored():
    assert parse_csv_line('"abc" \t ,def') == ["abc", "def"]


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["a", "b"])


def test_unclosed_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc,def')


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('ab"c,def')


def test_non_whitespace_after_closing_quote_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc"x,def')
