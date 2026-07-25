import pytest

from solution import split_quoted_csv


def test_empty_input_is_single_empty_field():
    assert split_quoted_csv("") == [""]


def test_simple_unquoted_fields():
    assert split_quoted_csv("alpha,beta,gamma") == ["alpha", "beta", "gamma"]


def test_empty_fields_from_adjacent_leading_and_trailing_commas():
    assert split_quoted_csv(",a,,b,") == ["", "a", "", "b", ""]


def test_unquoted_spaces_are_preserved():
    assert split_quoted_csv("  a , b  ,   ") == ["  a ", " b  ", "   "]


def test_quoted_commas_are_not_separators():
    assert split_quoted_csv('"a,b",c,"d,e,f"') == ["a,b", "c", "d,e,f"]


def test_escaped_quotes_inside_quoted_field():
    assert split_quoted_csv('"say ""hello""",plain') == ['say "hello"', "plain"]


def test_empty_quoted_fields():
    assert split_quoted_csv('"","",x') == ["", "", "x"]


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        split_quoted_csv(["a,b"])


def test_unterminated_quoted_field_raises_value_error():
    with pytest.raises(ValueError):
        split_quoted_csv('a,"unterminated')


def test_quote_inside_unquoted_field_raises_value_error():
    with pytest.raises(ValueError):
        split_quoted_csv('ab"cd,ef')


def test_character_after_closing_quote_raises_value_error():
    with pytest.raises(ValueError):
        split_quoted_csv('"abc" def')


def test_quote_cannot_start_after_unquoted_characters():
    with pytest.raises(ValueError):
        split_quoted_csv('x"abc"')
