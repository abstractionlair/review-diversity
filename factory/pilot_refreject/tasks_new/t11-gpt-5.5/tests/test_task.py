import pytest

from solution import parse_csv_line


def test_parses_simple_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_line_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_preserves_empty_fields_from_adjacent_and_edge_delimiters():
    assert parse_csv_line(",a,,b,") == ["", "a", "", "b", ""]


def test_preserves_spaces_in_unquoted_fields():
    assert parse_csv_line(" a , b ") == [" a ", " b "]


def test_quoted_field_may_contain_delimiters():
    assert parse_csv_line('"alpha,beta",gamma') == ["alpha,beta", "gamma"]


def test_doubled_quotes_inside_quoted_field_become_single_quote():
    assert parse_csv_line('"He said ""hello""",done') == ['He said "hello"', "done"]


def test_empty_quoted_field():
    assert parse_csv_line('""') == [""]


def test_custom_delimiter_is_used_and_allowed_inside_quotes():
    assert parse_csv_line('a;"b;c";', delimiter=";") == ["a", "b;c", ""]


def test_unterminated_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"alpha,beta')


def test_quote_in_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('alpha"beta,gamma')


def test_characters_after_closing_quote_raise_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"alpha" beta')


def test_line_must_be_string():
    with pytest.raises(TypeError):
        parse_csv_line(123)


def test_delimiter_must_be_single_non_quote_character():
    with pytest.raises(TypeError):
        parse_csv_line("a,b", delimiter=None)

    with pytest.raises(ValueError):
        parse_csv_line("a,b", delimiter="")

    with pytest.raises(ValueError):
        parse_csv_line("a,b", delimiter="::")

    with pytest.raises(ValueError):
        parse_csv_line("a,b", delimiter='"')
