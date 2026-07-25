import pytest
from solution import evaluate


# --- Basic arithmetic ---

def test_addition():
    assert evaluate("1 + 2") == 3.0

def test_subtraction():
    assert evaluate("10 - 3") == 7.0

def test_multiplication():
    assert evaluate("3 * 4") == 12.0

def test_division():
    assert evaluate("8 / 4") == 2.0

def test_division_float_result():
    assert evaluate("7 / 2") == 3.5

# --- Operator precedence and associativity ---

def test_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == 14.0

def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == 5.0

def test_left_associativity_division():
    assert evaluate("8 / 4 / 2") == 1.0

def test_mixed_precedence_chain():
    assert evaluate("2 + 3 * 4 - 1") == 13.0

# --- Parentheses ---

def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == 20.0

def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == 10.0

# --- Unary negation ---

def test_unary_minus_number():
    assert evaluate("-3 + 5") == 2.0

def test_unary_minus_parenthesis():
    assert evaluate("-(2 + 3)") == -5.0

def test_unary_minus_before_paren_with_addition():
    assert evaluate("-(3 * 2) + 10") == 4.0

def test_single_negative_number():
    assert evaluate("-7") == -7.0

# --- Decimal numbers ---

def test_decimal_literal():
    assert evaluate("1.5 * 2") == 3.0

def test_leading_dot_decimal():
    assert evaluate(".5 + .5") == 1.0

def test_trailing_dot_decimal():
    assert evaluate("2. + 1") == 3.0

# --- Whitespace ---

def test_whitespace_ignored():
    assert evaluate("  3  +  4  ") == 7.0

def test_no_whitespace():
    assert evaluate("3+4") == 7.0

# --- Return type ---

def test_return_type_is_float():
    result = evaluate("42")
    assert isinstance(result, float)

def test_single_integer_returns_float():
    assert evaluate("42") == 42.0

# --- Negative results ---

def test_negative_result():
    assert evaluate("3 - 10") == -7.0

# --- Edge cases / errors ---

def test_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")

def test_whitespace_only_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("   ")

def test_invalid_character_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("3 + 4 @ 2")

def test_unbalanced_open_paren_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")

def test_unbalanced_close_paren_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 + 2)")

def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")

def test_division_by_zero_expression():
    with pytest.raises(ZeroDivisionError):
        evaluate("5 / (3 - 3)")
