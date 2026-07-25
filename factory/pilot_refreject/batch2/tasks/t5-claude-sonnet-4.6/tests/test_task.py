import pytest
from solution import tokenize


def test_empty_string():
    assert tokenize("") == []


def test_whitespace_only():
    assert tokenize("   \t  ") == []


def test_single_integer():
    result = tokenize("42")
    assert result == [("NUMBER", 42.0)]


def test_single_float():
    result = tokenize("3.14")
    assert result == [("NUMBER", 3.14)]


def test_leading_decimal():
    result = tokenize(".5")
    assert result == [("NUMBER", 0.5)]


def test_trailing_decimal():
    result = tokenize("5.")
    assert result == [("NUMBER", 5.0)]


def test_simple_expression_with_spaces():
    result = tokenize("1 + 2")
    assert result == [("NUMBER", 1.0), ("OP", "+"), ("NUMBER", 2.0)]


def test_expression_no_spaces():
    result = tokenize("3+4*2")
    assert result == [
        ("NUMBER", 3.0),
        ("OP", "+"),
        ("NUMBER", 4.0),
        ("OP", "*"),
        ("NUMBER", 2.0),
    ]


def test_all_operators():
    result = tokenize("+-*/^")
    assert result == [
        ("OP", "+"),
        ("OP", "-"),
        ("OP", "*"),
        ("OP", "/"),
        ("OP", "^"),
    ]


def test_parentheses():
    result = tokenize("(1+2)")
    assert result == [
        ("LPAREN", "("),
        ("NUMBER", 1.0),
        ("OP", "+"),
        ("NUMBER", 2.0),
        ("RPAREN", ")"),
    ]


def test_complex_expression():
    result = tokenize("(3.14 * 2) ^ .5")
    assert result == [
        ("LPAREN", "("),
        ("NUMBER", 3.14),
        ("OP", "*"),
        ("NUMBER", 2.0),
        ("RPAREN", ")"),
        ("OP", "^"),
        ("NUMBER", 0.5),
    ]


def test_unary_minus_is_op():
    result = tokenize("-3")
    assert result == [("OP", "-"), ("NUMBER", 3.0)]


def test_invalid_character_raises_value_error():
    with pytest.raises(ValueError) as exc_info:
        tokenize("3 + x")
    assert "x" in str(exc_info.value)


def test_invalid_number_double_decimal_raises_value_error():
    with pytest.raises(ValueError):
        tokenize("1.2.3")


def test_order_preserved():
    result = tokenize("10 / 2 - 3")
    assert result == [
        ("NUMBER", 10.0),
        ("OP", "/"),
        ("NUMBER", 2.0),
        ("OP", "-"),
        ("NUMBER", 3.0),
    ]
