import pytest
from solution import evaluate


# --- Basic operations ---

def test_addition():
    assert evaluate("1 + 2") == pytest.approx(3.0)


def test_subtraction():
    assert evaluate("10 - 3") == pytest.approx(7.0)


def test_multiplication():
    assert evaluate("4 * 5") == pytest.approx(20.0)


def test_division():
    assert evaluate("9 / 4") == pytest.approx(2.25)


def test_division_produces_float():
    assert evaluate("1 / 2") == pytest.approx(0.5)


# --- Precedence and associativity ---

def test_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_left_associativity_division():
    assert evaluate("8 / 4 / 2") == pytest.approx(1.0)


# --- Parentheses ---

def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_nested_parentheses():
    assert evaluate("(1 + (2 * (3 + 4)))") == pytest.approx(15.0)


def test_double_parentheses():
    assert evaluate("((2 + 3))") == pytest.approx(5.0)


def test_mixed_precedence_with_parentheses():
    assert evaluate("2 * (3 + 4) - 1") == pytest.approx(13.0)


# --- Unary minus ---

def test_unary_minus_on_literal():
    assert evaluate("-5 + 3") == pytest.approx(-2.0)


def test_unary_minus_on_parenthesized_expression():
    assert evaluate("-(3 + 2)") == pytest.approx(-5.0)


def test_double_unary_minus():
    assert evaluate("--5") == pytest.approx(5.0)


def test_unary_minus_single_number():
    assert evaluate("-7") == pytest.approx(-7.0)


# --- Decimal literals ---

def test_decimal_literal():
    assert evaluate("1.5 * 2") == pytest.approx(3.0)


def test_leading_dot_decimal():
    assert evaluate(".5 + .5") == pytest.approx(1.0)


def test_trailing_dot_decimal():
    assert evaluate("2. + 1") == pytest.approx(3.0)


# --- Whitespace ---

def test_whitespace_tolerance():
    assert evaluate("  3  +  4  ") == pytest.approx(7.0)


def test_no_whitespace():
    assert evaluate("3+4") == pytest.approx(7.0)


# --- Single number ---

def test_single_integer():
    assert evaluate("42") == pytest.approx(42.0)


def test_single_negative():
    assert evaluate("-7") == pytest.approx(-7.0)


# --- Edge cases / error conditions ---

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


def test_consecutive_binary_operators_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 ++ 2")


def test_leading_binary_operator_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("* 3")


def test_trailing_operator_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 +")


def test_return_type_is_float():
    result = evaluate("6")
    assert isinstance(result, float)
