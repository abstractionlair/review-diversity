import pytest
from solution import evaluate


# --- Basic arithmetic ---

def test_addition():
    assert evaluate("1 + 2") == pytest.approx(3.0)


def test_subtraction():
    assert evaluate("10 - 3") == pytest.approx(7.0)


def test_multiplication():
    assert evaluate("4 * 5") == pytest.approx(20.0)


def test_division():
    assert evaluate("9 / 4") == pytest.approx(2.25)


def test_division_fraction():
    assert evaluate("1 / 2") == pytest.approx(0.5)


# --- Operator precedence and associativity ---

def test_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_precedence_mul_over_sub():
    assert evaluate("10 - 2 * 3") == pytest.approx(4.0)


def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_left_associativity_division():
    assert evaluate("8 / 4 / 2") == pytest.approx(1.0)


def test_mixed_precedence():
    assert evaluate("2 + 3 * 4 - 1") == pytest.approx(13.0)


# --- Parentheses ---

def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_nested_parentheses():
    assert evaluate("((2 + 3)) * (1 + (4 - 2))") == pytest.approx(15.0)


def test_parentheses_in_divisor():
    assert evaluate("10 / (2 + 3)") == pytest.approx(2.0)


# --- Unary minus ---

def test_unary_minus_simple():
    assert evaluate("-3") == pytest.approx(-3.0)


def test_unary_minus_in_expression():
    assert evaluate("-3 + 5") == pytest.approx(2.0)


def test_unary_minus_parenthesized():
    assert evaluate("-(2 + 3)") == pytest.approx(-5.0)


def test_unary_minus_double_negation():
    assert evaluate("--3") == pytest.approx(3.0)


def test_unary_minus_after_binary_operator():
    assert evaluate("5 * -2") == pytest.approx(-10.0)


def test_unary_minus_after_binary_operator_add():
    assert evaluate("5 + -2") == pytest.approx(3.0)


# --- Decimal literals ---

def test_decimal_literal():
    assert evaluate("1.5 * 2") == pytest.approx(3.0)


def test_leading_dot_decimal():
    assert evaluate(".5 + .5") == pytest.approx(1.0)


def test_trailing_dot_decimal():
    assert evaluate("2. + 1") == pytest.approx(3.0)


# --- Whitespace ---

def test_whitespace_ignored():
    assert evaluate("  3  +   4  ") == pytest.approx(7.0)


def test_tabs_ignored():
    assert evaluate("3\t*\t4") == pytest.approx(12.0)


# --- Return type ---

def test_returns_float():
    result = evaluate("6")
    assert isinstance(result, float)
    assert result == 6.0


# --- Edge cases: errors ---

def test_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")


def test_blank_string_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("   ")


def test_invalid_character_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 + 2 @ 3")


def test_unbalanced_open_paren_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")


def test_unbalanced_close_paren_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 + 2)")


def test_missing_right_operand_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 +")


def test_missing_left_operand_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("* 2")


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")


def test_division_by_zero_expression():
    with pytest.raises(ZeroDivisionError):
        evaluate("5 / (3 - 3)")
