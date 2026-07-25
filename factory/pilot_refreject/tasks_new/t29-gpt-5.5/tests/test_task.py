import pytest

from solution import parse_csv_line


def test_parses_simple_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_preserves_spaces_in_unquoted_fields():
    assert parse_csv_line(" alpha , beta,gamma ") == [" alpha ", " beta", "gamma "]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_consecutive_and_trailing_commas_create_empty_fields():
    assert parse_csv_line("a,,b,") == ["a", "", "b", ""]


def test_quoted_fields_allow_commas_and_empty_quoted_field():
    assert parse_csv_line('"a,b","",c') == ["a,b", "", "c"]


def test_escaped_double_quotes_inside_quoted_field():
    assert parse_csv_line('"She said ""hi""",ok') == ['She said "hi"', "ok"]


def test_quote_inside_unquoted_field_is_invalid():
    with pytest.raises(ValueError):
        parse_csv_line('ab"cd,ef')


def test_unterminated_quoted_field_is_invalid():
    with pytest.raises(ValueError):
        parse_csv_line('"abc,def')


def test_character_after_closing_quote_is_invalid_even_space():
    with pytest.raises(ValueError):
        parse_csv_line('"abc" ,def')


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["a,b"])
