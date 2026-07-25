import pytest

from solution import parse_csv_line


def test_parses_simple_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_consecutive_leading_and_trailing_commas_create_empty_fields():
    assert parse_csv_line(",a,,b,") == ["", "a", "", "b", ""]


def test_unquoted_fields_preserve_spaces():
    assert parse_csv_line(" left , middle value ,right ") == [
        " left ",
        " middle value ",
        "right ",
    ]


def test_quoted_field_can_contain_comma():
    assert parse_csv_line('"last, first",age') == ["last, first", "age"]


def test_quoted_fields_unescape_double_quotes():
    assert parse_csv_line('"a ""quoted"" word",""""') == [
        'a "quoted" word',
        '"',
    ]


def test_empty_quoted_field_is_empty_string():
    assert parse_csv_line('"",x') == ["", "x"]


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('abc"def,ghi')


def test_leading_space_before_quote_makes_quote_invalid_in_unquoted_field():
    with pytest.raises(ValueError):
        parse_csv_line(' "abc",def')


def test_unclosed_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc,def')


def test_character_after_closing_quote_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc" def')


def test_newline_character_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc\ndef",x')


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["a", "b"])
