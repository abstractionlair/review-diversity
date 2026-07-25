import pytest
from solution import tokenize


def test_empty_string_returns_empty_list():
    assert tokenize("") == []


def test_whitespace_only_returns_empty_list():
    assert tokenize("   \t\n  ") == []


def test_single_integer_number():
    result = tokenize("42")
    assert result == [("NUMBER", 42.0)]


def test_single_float_number():
    result = tokenize("3.14")
    assert result == [("NUMBER", 3.14)]


def test_number_value_is_float_type():
    result = tokenize("10")
    assert len(result) == 1
    assert result[0][0] == "NUMBER"
    assert isinstance(result[0][1], float)


def test_operators_recognized():
    result = tokenize("+-*/^")
    assert result == [
        ("OP", "+"),
        ("OP", "-"),
        ("OP", "*"),
        ("OP", "/"),
        ("OP", "^"),
    ]


def test_parentheses_recognized():
    result = tokenize("()")
    assert result == [("LPAREN", "("), ("RPAREN", ")")]


def test_identifier_simple():
    result = tokenize("foo")
    assert result == [("IDENT", "foo")]


def test_identifier_with_underscore_and_digits():
    result = tokenize("foo_bar1")
    assert result == [("IDENT", "foo_bar1")]


def test_identifier_starting_with_underscore():
    result = tokenize("_x")
    assert result == [("IDENT", "_x")]


def test_complex_expression_with_whitespace():
    result = tokenize("foo_1 * (bar + 2)")
    assert result == [
        ("IDENT", "foo_1"),
        ("OP", "*"),
        ("LPAREN", "("),
        ("IDENT", "bar"),
        ("OP", "+"),
        ("NUMBER", 2.0),
        ("RPAREN", ")"),
    ]


def test_expression_no_whitespace():
    result = tokenize("x+y")
    assert result == [("IDENT", "x"), ("OP", "+"), ("IDENT", "y")]


def test_leading_decimal_raises_value_error():
    with pytest.raises(ValueError):
        tokenize(".5")


def test_trailing_decimal_raises_value_error():
    with pytest.raises(ValueError):
        tokenize("3.")


def test_unknown_character_raises_value_error():
    with pytest.raises(ValueError):
        tokenize("x @ y")


def test_mixed_expression():
    result = tokenize("x^2 + 1.5")
    assert result == [
        ("IDENT", "x"),
        ("OP", "^"),
        ("NUMBER", 2.0),
        ("OP", "+"),
        ("NUMBER", 1.5),
    ]
