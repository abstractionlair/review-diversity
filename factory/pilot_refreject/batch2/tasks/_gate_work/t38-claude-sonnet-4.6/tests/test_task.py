import pytest
from solution import tokenize


def test_empty_string():
    assert tokenize("") == []


def test_whitespace_only():
    assert tokenize("   ") == []
    assert tokenize("\t\t") == []


def test_single_integer():
    assert tokenize("42") == [("NUMBER", "42")]


def test_multi_digit_integer():
    assert tokenize("100") == [("NUMBER", "100")]


def test_zero():
    assert tokenize("0") == [("NUMBER", "0")]


def test_decimal_number():
    assert tokenize("3.14") == [("NUMBER", "3.14")]


def test_decimal_trailing_zero():
    assert tokenize("10.0") == [("NUMBER", "10.0")]


def test_simple_addition():
    assert tokenize("1+2") == [("NUMBER", "1"), ("PLUS", "+"), ("NUMBER", "2")]


def test_expression_with_spaces():
    assert tokenize("1 + 2") == [("NUMBER", "1"), ("PLUS", "+"), ("NUMBER", "2")]


def test_all_operators():
    result = tokenize("+-*/")
    assert result == [
        ("PLUS", "+"),
        ("MINUS", "-"),
        ("STAR", "*"),
        ("SLASH", "/"),
    ]


def test_parentheses_only():
    assert tokenize("()") == [("LPAREN", "("), ("RPAREN", ")")]


def test_complex_expression():
    result = tokenize("(1 + 2) * 3.0 / 4")
    expected = [
        ("LPAREN", "("),
        ("NUMBER", "1"),
        ("PLUS", "+"),
        ("NUMBER", "2"),
        ("RPAREN", ")"),
        ("STAR", "*"),
        ("NUMBER", "3.0"),
        ("SLASH", "/"),
        ("NUMBER", "4"),
    ]
    assert result == expected


def test_invalid_character_raises_value_error():
    with pytest.raises(ValueError) as exc_info:
        tokenize("1 @ 2")
    assert "@" in str(exc_info.value)


def test_invalid_character_hash():
    with pytest.raises(ValueError) as exc_info:
        tokenize("1 + # 2")
    assert "#" in str(exc_info.value)


def test_standalone_decimal_point_raises_value_error():
    with pytest.raises(ValueError):
        tokenize(".")


def test_decimal_not_starting_with_digit_raises():
    # ".5" — decimal point not preceded by a digit
    with pytest.raises(ValueError):
        tokenize(".5")


def test_minus_is_always_minus_token():
    # Tokenizer does not handle unary minus; '-' is always MINUS
    result = tokenize("3 - 2")
    assert result == [("NUMBER", "3"), ("MINUS", "-"), ("NUMBER", "2")]


def test_number_value_exact_substring():
    result = tokenize("007")
    assert result == [("NUMBER", "007")]


def test_tabs_ignored():
    result = tokenize("1\t+\t2")
    assert result == [("NUMBER", "1"), ("PLUS", "+"), ("NUMBER", "2")]
