import pytest
from solution import evaluate


# Basic arithmetic operations
def test_addition():
    assert evaluate("1 + 2") == pytest.approx(3.0)


def test_subtraction():
    assert evaluate("10 - 3") == pytest.approx(7.0)


def test_multiplication():
    assert evaluate("3 * 4") == pytest.approx(12.0)


def test_division():
    assert evaluate("8 / 4") == pytest.approx(2.0)


# Operator precedence
def test_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_precedence_chained_mixed():
    assert evaluate("2 + 3 * 4 - 1") == pytest.approx(13.0)


# Left-associativity
def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_left_associativity_division():
    assert evaluate("24 / 4 / 2") == pytest.approx(3.0)


# Parentheses
def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == pytest.approx(10.0)


# Unary negation
def test_unary_negation_at_start():
    assert evaluate("-3 + 1") == pytest.approx(-2.0)


def test_unary_negation_after_operator():
    assert evaluate("5 * -2") == pytest.approx(-10.0)


def test_unary_negation_on_parenthesized_group():
    assert evaluate("-(3 + 2)") == pytest.approx(-5.0)


def test_single_negative_number():
    assert evaluate("-7") == pytest.approx(-7.0)


# Decimal literals
def test_decimal_literals():
    assert evaluate("1.5 + 2.5") == pytest.approx(4.0)


def test_leading_dot_decimal():
    assert evaluate(".5 * 2") == pytest.approx(1.0)


# Division producing float
def test_division_float_result():
    assert evaluate("7 / 2") == pytest.approx(3.5)


# Whitespace handling
def test_whitespace_ignored():
    assert evaluate("  3  *  4  ") == pytest.approx(12.0)


def test_tabs_ignored():
    assert evaluate("2\t+\t3") == pytest.approx(5.0)


# Single number
def test_single_positive_number():
    assert evaluate("42") == pytest.approx(42.0)


# Error: division by zero
def test_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")


# Error: invalid expressions
def test_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")


def test_whitespace_only_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("   ")


def test_consecutive_operators_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("2 ++ 3")


def test_mismatched_parentheses_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")


def test_trailing_operator_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("3 +")


def test_unrecognized_character_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("3 @ 4")
