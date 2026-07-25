import pytest
from solution import evaluate


# ── Basic arithmetic ──────────────────────────────────────────────────────────

def test_addition():
    assert evaluate("3 + 4") == 7.0

def test_subtraction():
    assert evaluate("10 - 3") == 7.0

def test_multiplication():
    assert evaluate("3 * 4") == 12.0

def test_division_exact():
    assert evaluate("8 / 2") == 4.0

def test_division_float_result():
    assert evaluate("7 / 2") == 3.5

# ── Operator precedence ───────────────────────────────────────────────────────

def test_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == 14.0

def test_precedence_mul_over_sub():
    assert evaluate("10 - 2 * 3") == 4.0

# ── Left-to-right associativity ───────────────────────────────────────────────

def test_left_assoc_subtraction():
    assert evaluate("10 - 3 - 2") == 5.0

def test_left_assoc_division():
    assert evaluate("8 / 2 / 2") == 2.0

# ── Parentheses ───────────────────────────────────────────────────────────────

def test_parens_override_precedence():
    assert evaluate("(2 + 3) * 4") == 20.0

def test_parens_right_side():
    assert evaluate("2 * (3 + 4)") == 14.0

def test_nested_parens():
    assert evaluate("((2 + 3) * (1 + 1))") == 10.0

# ── Unary minus ───────────────────────────────────────────────────────────────

def test_unary_minus_literal():
    assert evaluate("-3 + 5") == 2.0

def test_unary_minus_both_operands():
    assert evaluate("-3 * -2") == 6.0

def test_unary_minus_paren():
    assert evaluate("-(3 + 2)") == -5.0

def test_unary_minus_paren_with_op():
    assert evaluate("-(3 + 2) * 2") == -10.0

# ── Single operand ────────────────────────────────────────────────────────────

def test_single_positive_operand():
    assert evaluate("42") == 42.0

def test_single_negative_operand():
    assert evaluate("-7") == -7.0

# ── Decimal literals ──────────────────────────────────────────────────────────

def test_decimal_literal():
    assert evaluate("1.5 * 2") == 3.0

def test_decimal_addition():
    result = evaluate("0.1 + 0.2")
    assert abs(result - 0.3) < 1e-9

# ── Whitespace handling ───────────────────────────────────────────────────────

def test_extra_whitespace():
    assert evaluate("  3  +  4  ") == 7.0

def test_tabs_as_whitespace():
    assert evaluate("3\t*\t4") == 12.0

# ── Edge cases / errors ───────────────────────────────────────────────────────

def test_empty_string_raises():
    with pytest.raises(ValueError):
        evaluate("")

def test_whitespace_only_raises():
    with pytest.raises(ValueError):
        evaluate("   ")

def test_mismatched_open_paren_raises():
    with pytest.raises(ValueError):
        evaluate("(2 + 3")

def test_mismatched_close_paren_raises():
    with pytest.raises(ValueError):
        evaluate("2 + 3)")

def test_invalid_character_raises():
    with pytest.raises(ValueError):
        evaluate("2 + 3 @ 4")

def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("5 / 0")

def test_consecutive_operators_raises():
    with pytest.raises(ValueError):
        evaluate("2 + * 3")
