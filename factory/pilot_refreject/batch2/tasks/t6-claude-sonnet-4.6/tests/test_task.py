import pytest
from solution import evaluate


# --- Basic arithmetic ---

def test_addition():
    assert evaluate("1 + 2") == pytest.approx(3.0)


def test_subtraction():
    assert evaluate("10 - 4") == pytest.approx(6.0)


def test_multiplication():
    assert evaluate("3 * 7") == pytest.approx(21.0)


def test_true_division():
    assert evaluate("7 / 2") == pytest.approx(3.5)


# --- Operator precedence ---

def test_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_precedence_div_over_sub():
    assert evaluate("10 - 6 / 2") == pytest.approx(7.0)


# --- Parentheses ---

def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == pytest.approx(10.0)


# --- Unary negation ---

def test_leading_unary_minus():
    assert evaluate("-3 + 5") == pytest.approx(2.0)


def test_unary_minus_inside_parens():
    assert evaluate("(-3 * 2)") == pytest.approx(-6.0)


def test_unary_minus_after_operator():
    assert evaluate("5 * -3") == pytest.approx(-15.0)


def test_unary_minus_after_division():
    assert evaluate("10 / -2") == pytest.approx(-5.0)


# --- Left-associativity ---

def test_left_associative_subtraction():
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_left_associative_division():
    assert evaluate("8 / 2 / 2") == pytest.approx(2.0)


# --- Floating-point literals ---

def test_float_literal():
    assert evaluate("1.5 * 2") == pytest.approx(3.0)


def test_float_result_type():
    result = evaluate("6 / 2")
    assert isinstance(result, float)
    assert result == pytest.approx(3.0)


# --- Single number ---

def test_single_positive_number():
    assert evaluate("42") == pytest.approx(42.0)


def test_single_negative_number():
    assert evaluate("-7") == pytest.approx(-7.0)


# --- Whitespace ---

def test_whitespace_ignored():
    assert evaluate("  3   +   4  ") == pytest.approx(7.0)


def test_tabs_ignored():
    assert evaluate("3\t*\t4") == pytest.approx(12.0)


# --- Error conditions ---

def test_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")


def test_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")


def test_whitespace_only_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("   ")


def test_unmatched_open_paren_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")


def test_unmatched_close_paren_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 + 2)")


def test_unrecognized_character_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("2 ^ 3")


def test_consecutive_operators_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("2 ++ 3")


# --- Complex expression ---

def test_complex_expression():
    # -1 * (2 + 3) + 4 * (5 - 1) / 2 = -5 + 8 = 3
    assert evaluate("-1 * (2 + 3) + 4 * (5 - 1) / 2") == pytest.approx(3.0)
