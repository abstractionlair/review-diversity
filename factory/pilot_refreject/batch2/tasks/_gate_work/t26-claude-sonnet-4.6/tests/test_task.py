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
    assert evaluate("7 / 2") == 3.5

# --- Precedence and associativity ---

def test_operator_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == 14.0

def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == 5.0

def test_left_associativity_division():
    assert evaluate("8 / 2 / 2") == 2.0

# --- Parentheses ---

def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == 20.0

def test_nested_parentheses():
    assert evaluate("((2 + 3)) * (1 + 1)") == 10.0

# --- Unary negation ---

def test_unary_negation_literal():
    assert evaluate("-3 + 5") == 2.0

def test_unary_negation_parenthesized():
    assert evaluate("-(2 + 3)") == -5.0

def test_unary_negation_with_multiplication():
    assert evaluate("-3 * -2") == 6.0

# --- Decimal literals ---

def test_decimal_literal():
    assert evaluate("1.5 * 2") == 3.0

def test_decimal_leading_dot():
    assert evaluate(".5 + .5") == 1.0

def test_decimal_trailing_dot():
    assert evaluate("2. + 1") == 3.0

# --- Whitespace ---

def test_whitespace_ignored():
    assert evaluate("  3  +  4  ") == 7.0

def test_tabs_ignored():
    assert evaluate("3\t*\t4") == 12.0

# --- Standalone number ---

def test_standalone_number():
    assert evaluate("42") == 42.0

def test_standalone_float():
    assert evaluate("3.14") == pytest.approx(3.14)

# --- Edge cases: errors ---

def test_empty_string_raises():
    with pytest.raises(ValueError, match="Empty expression"):
        evaluate("")

def test_whitespace_only_raises():
    with pytest.raises(ValueError, match="Empty expression"):
        evaluate("   ")

def test_unmatched_open_paren_raises():
    with pytest.raises(ValueError, match="Mismatched parentheses"):
        evaluate("(1 + 2")

def test_unmatched_close_paren_raises():
    with pytest.raises(ValueError, match="Mismatched parentheses"):
        evaluate("1 + 2)")

def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError, match="Division by zero"):
        evaluate("1 / 0")

def test_division_by_zero_expression_raises():
    with pytest.raises(ZeroDivisionError, match="Division by zero"):
        evaluate("5 / (3 - 3)")

def test_invalid_character_raises():
    with pytest.raises(ValueError, match="Invalid character"):
        evaluate("1 + 2 & 3")

def test_invalid_character_letter_raises():
    with pytest.raises(ValueError, match="Invalid character"):
        evaluate("1 + x")

def test_malformed_trailing_operator():
    with pytest.raises(ValueError, match="Malformed expression"):
        evaluate("1 +")

def test_malformed_leading_operator():
    with pytest.raises(ValueError, match="Malformed expression"):
        evaluate("* 2")

def test_malformed_double_operator():
    with pytest.raises(ValueError, match="Malformed expression"):
        evaluate("1 + + 2")

# --- Combined ---

def test_complex_expression():
    assert evaluate("3 + 4 * 2 / (1 - 5)") == pytest.approx(3 + 4 * 2 / (1 - 5))

def test_all_operators_precedence():
    assert evaluate("2 * 3 + 4 / 2 - 1") == pytest.approx(2 * 3 + 4 / 2 - 1)
