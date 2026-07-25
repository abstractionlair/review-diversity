import pytest

from solution import parse_csv_line


def test_splits_simple_unquoted_fields():
    assert parse_csv_line("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_input_is_single_empty_field():
    assert parse_csv_line("") == [""]


def test_leading_comma_creates_empty_first_field():
    assert parse_csv_line(",alpha,beta") == ["", "alpha", "beta"]


def test_trailing_comma_creates_empty_last_field():
    assert parse_csv_line("alpha,beta,") == ["alpha", "beta", ""]


def test_consecutive_commas_create_empty_middle_fields():
    assert parse_csv_line("alpha,,beta,,,gamma") == [
        "alpha",
        "",
        "beta",
        "",
        "",
        "gamma",
    ]


def test_unquoted_fields_preserve_spaces():
    assert parse_csv_line("  alpha , beta  ,   ") == ["  alpha ", " beta  ", "   "]


def test_quoted_field_may_contain_comma_and_spaces():
    assert parse_csv_line('"alpha, beta",gamma') == ["alpha, beta", "gamma"]


def test_empty_quoted_field_is_valid():
    assert parse_csv_line('alpha,"",beta') == ["alpha", "", "beta"]


def test_escaped_quotes_inside_quoted_field():
    assert parse_csv_line('"a ""quoted"" word",tail') == ['a "quoted" word', "tail"]


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_csv_line(["alpha", "beta"])


def test_unterminated_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('alpha,"unterminated')


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('alpha,be"ta,gamma')


def test_character_after_closing_quote_raises_value_error():
    with pytest.raises(ValueError):
        parse_csv_line('"alpha" beta,gamma')
