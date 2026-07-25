import pytest
from solution import tokenize


def test_empty_string():
    assert tokenize("") == []


def test_only_whitespace():
    assert tokenize("   \t  ") == []


def test_single_integer():
    assert tokenize("42") == [("NUMBER", 42.0)]


def test_single_float():
    assert tokenize("3.14") == [("NUMBER", 3.14)]


def test_float_leading_dot():
    assert tokenize(".5") == [("NUMBER", 0.5)]


def test_float_trailing_dot():
    assert tokenize("5.") == [("NUMBER", 5.0)]


def test_simple_addition():
    assert tokenize("1 + 2") == [("NUMBER", 1.0), ("OP", "+"), ("NUMBER", 2.0)]


def test_all_operators():
    result = tokenize("1+2-3*4/5^6")
    assert result == [
        ("NUMBER", 1.0),
        ("OP", "+"),
        ("NUMBER", 2.0),
        ("OP", "-"),
        ("NUMBER", 3.0),
        ("OP", "*"),
        ("NUMBER", 4.0),
        ("OP", "/"),
        ("NUMBER", 5.0),
        ("OP", "^"),
        ("NUMBER", 6.0),
    ]


def test_parentheses():
    result = tokenize("(1.5 + .5) * 3.")
    assert result == [
        ("LPAREN", "("),
        ("NUMBER", 1.5),
        ("OP", "+"),
        ("NUMBER", 0.5),
        ("RPAREN", ")"),
        ("OP", "*"),
        ("NUMBER", 3.0),
    ]


def test_unary_minus_is_op():
    result = tokenize("-1")
    assert result == [("OP", "-"), ("NUMBER", 1.0)]


def test_multidigit_number():
    result = tokenize("123 + 456")
    assert result == [("NUMBER", 123.0), ("OP", "+"), ("NUMBER", 456.0)]


def test_invalid_character_raises():
    with pytest.raises(ValueError):
        tokenize("1 + @")


def test_invalid_character_letter_raises():
    with pytest.raises(ValueError):
        tokenize("3.14 * x")


def test_consecutive_decimal_points_raises():
    with pytest.raises(ValueError):
        tokenize("1..2")


def test_lone_decimal_point_raises():
    with pytest.raises(ValueError):
        tokenize("1 + . + 2")


def test_power_operator():
    result = tokenize("10 ^ 2")
    assert result == [("NUMBER", 10.0), ("OP", "^"), ("NUMBER", 2.0)]
