import math
import pytest
from solution import evaluate


# --- Basic arithmetic ---

def test_addition():
    assert evaluate("3 + 4") == 7.0

def test_subtraction():
    assert evaluate("10 - 3") == 7.0

def test_multiplication():
    assert evaluate("3 * 4") == 12.0

def test_division():
    assert evaluate("8 / 4") == 2.0

def test_division_produces_float():
    assert evaluate("7 / 2") == 3.5
    assert isinstance(evaluate("7 / 2"), float)

def test_single_integer():
    assert evaluate("42") == 42.0
    assert isinstance(evaluate("42"), float)

def test_single_decimal():
    result = evaluate("3.14")
    assert math.isclose(result, 3.14, rel_tol=1e-9)

# --- Precedence and associativity ---

def test_operator_precedence_mul_over_add():
    # 2 + 3 * 4 = 2 + 12 = 14, not (2+3)*4 = 20
    assert evaluate("2 + 3 * 4") == 14.0

def test_operator_precedence_div_over_sub():
    # 10 - 8 / 2 = 10 - 4 = 6
    assert evaluate("10 - 8 / 2") == 6.0

def test_left_associativity_subtraction():
    # 10 - 3 - 2 = (10 - 3) - 2 = 5, not 10 - (3 - 2) = 9
    assert evaluate("10 - 3 - 2") == 5.0

def test_left_associativity_division():
    # 16 / 4 / 2 = (16 / 4) / 2 = 2, not 16 / (4 / 2) = 8
    assert evaluate("16 / 4 / 2") == 2.0

# --- Parentheses ---

def test_parentheses_override_precedence():
    # (2 + 3) * 4 = 20
    assert evaluate("(2 + 3) * 4") == 20.0

def test_nested_parentheses():
    # 2 * (3 + (4 - 1)) = 2 * (3 + 3) = 2 * 6 = 12
    assert evaluate("2 * (3 + (4 - 1))") == 12.0

def test_double_nested_parentheses():
    assert evaluate("((2 + 3))") == 5.0

def test_parenthesized_single_number():
    assert evaluate("(7)") == 7.0

# --- Whitespace ---

def test_whitespace_ignored():
    assert evaluate("  3  +  4  ") == 7.0

def test_no_whitespace():
    assert evaluate("3+4") == 7.0

# --- Decimals ---

def test_decimal_addition():
    result = evaluate("1.5 + 2.5")
    assert math.isclose(result, 4.0, rel_tol=1e-9)

def test_decimal_multiplication():
    result = evaluate("0.1 * 10")
    assert math.isclose(result, 1.0, rel_tol=1e-6)

# --- Error cases ---

def test_empty_string_raises():
    with pytest.raises(ValueError):
        evaluate("")

def test_whitespace_only_raises():
    with pytest.raises(ValueError):
        evaluate("   ")

def test_division_by_zero_raises():
    with pytest.raises(ValueError):
        evaluate("4 / 0")

def test_unmatched_open_paren_raises():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")

def test_unmatched_close_paren_raises():
    with pytest.raises(ValueError):
        evaluate("1 + 2)")

def test_trailing_operator_raises():
    with pytest.raises(ValueError):
        evaluate("1 +")

def test_leading_operator_raises():
    with pytest.raises(ValueError):
        evaluate("* 3")

def test_unknown_character_raises():
    with pytest.raises(ValueError):
        evaluate("1 $ 2")

def test_return_type_is_float():
    result = evaluate("2 + 3")
    assert isinstance(result, float)
    assert result == 5.0
