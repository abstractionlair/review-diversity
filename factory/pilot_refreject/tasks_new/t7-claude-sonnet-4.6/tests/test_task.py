import pytest
from solution import tokenize


def test_empty_string():
    assert tokenize("") == []


def test_whitespace_only():
    assert tokenize("   \t\n  ") == []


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


def test_operators():
    result = tokenize("+ - * / ^")
    assert result == [
        ("OP", "+"),
        ("OP", "-"),
        ("OP", "*"),
        ("OP", "/"),
        ("OP", "^"),
    ]


def test_parentheses():
    result = tokenize("()")
    assert result == [("LPAREN", "("), ("RPAREN", ")")]


def test_identifier_simple():
    result = tokenize("x")
    assert result == [("IDENT", "x")]


def test_identifier_multichar():
    result = tokenize("my_var2")
    assert result == [("IDENT", "my_var2")]


def test_identifier_underscore_start():
    result = tokenize("_hidden")
    assert result == [("IDENT", "_hidden")]


def test_mixed_expression():
    result = tokenize("3.14 * (x_1 + .5) / 2.")
    assert result == [
        ("NUMBER", 3.14),
        ("OP", "*"),
        ("LPAREN", "("),
        ("IDENT", "x_1"),
        ("OP", "+"),
        ("NUMBER", 0.5),
        ("RPAREN", ")"),
        ("OP", "/"),
        ("NUMBER", 2.0),
    ]


def test_adjacent_tokens_no_spaces():
    result = tokenize("2+3")
    assert result == [("NUMBER", 2.0), ("OP", "+"), ("NUMBER", 3.0)]


def test_number_value_is_float():
    result = tokenize("7")
    assert len(result) == 1
    token_type, token_value = result[0]
    assert token_type == "NUMBER"
    assert isinstance(token_value, float)
    assert token_value == 7.0


def test_unknown_character_raises_value_error():
    with pytest.raises(ValueError, match="@"):
        tokenize("x + @")


def test_unknown_character_message_contains_char():
    bad_char = "#"
    with pytest.raises(ValueError) as exc_info:
        tokenize(f"1 {bad_char} 2")
    assert bad_char in str(exc_info.value)
