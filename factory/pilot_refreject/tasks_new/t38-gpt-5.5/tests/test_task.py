import pytest

from solution import parse_csv_line


def test_simple_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_leading_consecutive_and_trailing_empty_fields():
    assert parse_csv_line(",a,,b,") == ["", "a", "", "b", ""]


def test_unquoted_fields_preserve_spaces():
    assert parse_csv_line(" left , middle ,right ") == [" left ", " middle ", "right "]


def test_quoted_field_may_contain_comma():
    assert parse_csv_line('"last, first",age') == ["last, first", "age"]


def test_escaped_double_quote_inside_quoted_field():
    assert parse_csv_line('"a ""quoted"" word",x') == ['a "quoted" word', "x"]


def test_empty_quoted_field_and_empty_unquoted_field():
    assert parse_csv_line('"",,"x"') == ["", "", "x"]


def test_trailing_empty_field_after_quoted_field():
    assert parse_csv_line('"value",') == ["value", ""]


def test_quote_inside_unquoted_field_is_invalid():
    with pytest.raises(ValueError):
        parse_csv_line('ab"cd,ef')


def test_character_after_closing_quote_is_invalid():
    with pytest.raises(ValueError):
        parse_csv_line('"ab"cd')


def test_unterminated_quoted_field_is_invalid():
    with pytest.raises(ValueError):
        parse_csv_line('"ab,c')


def test_non_string_input_is_invalid():
    with pytest.raises(TypeError):
        parse_csv_line(["a,b"])
