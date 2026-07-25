import pytest

from solution import parse_csv_line


def test_parses_basic_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_consecutive_commas_create_empty_fields():
    assert parse_csv_line("a,,b") == ["a", "", "b"]


def test_trailing_comma_creates_final_empty_field():
    assert parse_csv_line("a,b,") == ["a", "b", ""]


def test_quoted_field_may_contain_comma():
    assert parse_csv_line('"last, first",age') == ["last, first", "age"]


def test_escaped_quotes_inside_quoted_field():
    assert parse_csv_line('"a ""quoted"" word",x') == ['a "quoted" word', "x"]


def test_empty_quoted_field():
    assert parse_csv_line('"",value') == ["", "value"]


def test_spaces_are_preserved_not_stripped():
    assert parse_csv_line(' a ," b ",c ') == [" a ", " b ", "c "]


def test_unterminated_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"missing end')


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('ab"cd,ef')


def test_characters_after_closing_quote_raise_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"abc"def')


@pytest.mark.parametrize("bad_line", ["a\nb", "a\rb"])
def test_record_separator_characters_raise_value_error(bad_line):
    with pytest.raises(ValueError):
        parse_csv_line(bad_line)


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["a,b"])
