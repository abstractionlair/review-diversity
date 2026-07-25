import pytest

from solution import parse_csv_line


def test_unquoted_fields_split_on_commas():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_empty_fields_at_edges_and_between_commas():
    assert parse_csv_line(",a,,") == ["", "a", "", ""]


def test_quoted_field_may_contain_commas():
    assert parse_csv_line('"a,b,c",d') == ["a,b,c", "d"]


def test_escaped_double_quotes_inside_quoted_field():
    assert parse_csv_line('"a ""quoted"" word",""""') == ['a "quoted" word', '"']


def test_mixed_quoted_and_unquoted_fields():
    assert parse_csv_line('plain,"quoted",end') == ["plain", "quoted", "end"]


def test_whitespace_is_preserved_in_unquoted_fields():
    assert parse_csv_line("  alpha \t, beta  ") == ["  alpha \t", " beta  "]


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["not", "a", "string"])


def test_unterminated_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('a,"unterminated')


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('abc"def,ghi')


def test_characters_after_closing_quote_raise_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc"def')
