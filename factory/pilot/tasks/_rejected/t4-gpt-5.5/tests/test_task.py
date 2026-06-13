import pytest

from solution import split_record


def test_splits_basic_unquoted_fields():
    assert split_record("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_line_is_one_empty_field():
    assert split_record("") == [""]


def test_consecutive_and_trailing_delimiters_create_empty_fields():
    assert split_record("a,,b,") == ["a", "", "b", ""]


def test_quoted_field_may_contain_delimiter():
    assert split_record('"last, first",age') == ["last, first", "age"]


def test_doubled_quotes_inside_quoted_field_become_literal_quote():
    assert split_record('"He said ""hi""",ok') == ['He said "hi"', "ok"]


def test_empty_quoted_field_and_whitespace_are_preserved():
    assert split_record('"","  x "') == ["", "  x "]


def test_custom_delimiter_is_supported():
    assert split_record('a;"b;c";', delimiter=";") == ["a", "b;c", ""]


def test_quote_inside_unquoted_field_is_invalid():
    with pytest.raises(ValueError):
        split_record('ab"cd,ef')


def test_unterminated_quoted_field_is_invalid():
    with pytest.raises(ValueError):
        split_record('"alpha,beta')


def test_character_after_closing_quote_before_delimiter_is_invalid():
    with pytest.raises(ValueError):
        split_record('"alpha" beta,gamma')


def test_invalid_delimiter_values_raise_value_error():
    for bad_delimiter in ("", "::", '"', "\n", "\r"):
        with pytest.raises(ValueError):
            split_record("a,b", delimiter=bad_delimiter)


def test_invalid_input_types_raise_type_error():
    with pytest.raises(TypeError):
        split_record(123)

    with pytest.raises(TypeError):
        split_record("a,b", delimiter=5)


def test_newline_or_carriage_return_in_line_is_invalid():
    for bad_line in ("a\nb", "a\rb"):
        with pytest.raises(ValueError):
            split_record(bad_line)
