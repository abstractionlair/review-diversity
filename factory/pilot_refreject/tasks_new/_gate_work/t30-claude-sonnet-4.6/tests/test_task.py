import pytest
from solution import evaluate

# ── basic arithmetic ──────────────────────────────────────────────────────────

def test_addition():
    assert evaluate("1 + 2") == pytest.approx(3.0)

def test_subtraction():
    assert evaluate("10 - 4") == pytest.approx(6.0)

def test_multiplication():
    assert evaluate("3 * 4") == pytest.approx(12.0)

def test_division_exact():
    assert evaluate("8 / 2") == pytest.approx(4.0)

def test_division_float_result():
    assert evaluate("7 / 2") == pytest.approx(3.5)

# ── precedence and associativity ──────────────────────────────────────────────

def test_operator_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)

def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)

def test_left_associativity_division():
    assert evaluate("8 / 4 / 2") == pytest.approx(1.0)

# ── parentheses ───────────────────────────────────────────────────────────────

def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)

def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == pytest.approx(10.0)

# ── unary minus ───────────────────────────────────────────────────────────────

def test_unary_minus_leading():
    assert evaluate("-3 + 5") == pytest.approx(2.0)

def test_unary_minus_inside_parens():
    assert evaluate("(-3 + 5)") == pytest.approx(2.0)

def test_unary_minus_on_subexpression():
    assert evaluate("-(3 + 2)") == pytest.approx(-5.0)

def test_unary_minus_with_multiplication():
    assert evaluate("4 * -2") == pytest.approx(-8.0)

# ── floating-point operands ───────────────────────────────────────────────────

def test_float_operands():
    assert evaluate("1.5 + 2.5") == pytest.approx(4.0)

def test_float_multiplication():
    assert evaluate("0.1 * 10") == pytest.approx(1.0)

# ── single token ──────────────────────────────────────────────────────────────

def test_single_positive_number():
    assert evaluate("42") == pytest.approx(42.0)

def test_single_negative_number():
    assert evaluate("-7") == pytest.approx(-7.0)

# ── whitespace ────────────────────────────────────────────────────────────────

def test_extra_whitespace():
    assert evaluate("  3   *   4  +   2 ") == pytest.approx(14.0)

# ── error conditions ──────────────────────────────────────────────────────────

def test_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")

def test_invalid_character_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("2 ^ 3")

def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")
