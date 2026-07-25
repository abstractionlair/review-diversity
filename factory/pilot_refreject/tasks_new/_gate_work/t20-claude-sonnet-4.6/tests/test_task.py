import pytest
from solution import evaluate


# --- Basic arithmetic ---

def test_addition():
    assert evaluate("2 + 3") == pytest.approx(5.0)


def test_subtraction_left_associative():
    # 10 - 3 - 2 must be (10 - 3) - 2 = 5, not 10 - (3 - 2) = 9
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_operator_precedence_mul_over_add():
    # 2 + 3 * 4 = 2 + 12 = 14, not (2+3)*4 = 20
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_true_division():
    assert evaluate("10 / 4") == pytest.approx(2.5)


def test_unary_minus_on_literal():
    assert evaluate("-3 + 5") == pytest.approx(2.0)


def test_unary_minus_on_parenthesized_group():
    assert evaluate("-(2 + 3)") == pytest.approx(-5.0)


def test_whitespace_ignored():
    assert evaluate("  6  *  7  ") == pytest.approx(42.0)


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (4 - 1))") == pytest.approx(15.0)


def test_floating_point_literals():
    assert evaluate("1.5 + 2.5") == pytest.approx(4.0)


def test_unary_minus_after_binary_operator():
    # 3 * -2 = -6
    assert evaluate("3 * -2") == pytest.approx(-6.0)


def test_combined_operations_left_to_right():
    # 2 * (3 + 4) / 7 = 14 / 7 = 2.0
    assert evaluate("2 * (3 + 4) / 7") == pytest.approx(2.0)


def test_return_type_is_float():
    result = evaluate("4 + 1")
    assert isinstance(result, float)


# --- Error / edge cases ---

def test_empty_string_raises():
    with pytest.raises(ValueError):
        evaluate("")


def test_whitespace_only_raises():
    with pytest.raises(ValueError):
        evaluate("   ")


def test_unbalanced_open_paren_raises():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")


def test_unbalanced_close_paren_raises():
    with pytest.raises(ValueError):
        evaluate("1 + 2)")


def test_division_by_zero_raises():
    with pytest.raises(ValueError):
        evaluate("6 / 0")


def test_missing_right_operand_raises():
    with pytest.raises(ValueError):
        evaluate("3 +")


def test_missing_left_operand_raises():
    with pytest.raises(ValueError):
        evaluate("* 3")


def test_unrecognized_character_raises():
    with pytest.raises(ValueError):
        evaluate("1 @ 2")
