import pytest
from solution import evaluate


def test_basic_addition():
    assert evaluate("1 + 2") == pytest.approx(3.0)


def test_basic_subtraction():
    assert evaluate("10 - 3") == pytest.approx(7.0)


def test_basic_multiplication():
    assert evaluate("4 * 5") == pytest.approx(20.0)


def test_basic_division():
    assert evaluate("8 / 4") == pytest.approx(2.0)


def test_operator_precedence_mul_over_add():
    # 2 + (3 * 4) = 14, not (2+3)*4 = 20
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_left_associativity_subtraction():
    # (10 - 3) - 2 = 5, not 10 - (3 - 2) = 9
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_left_associativity_division():
    # (12 / 4) / 3 = 1, not 12 / (4 / 3) = 9
    assert evaluate("12 / 4 / 3") == pytest.approx(1.0)


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == pytest.approx(10.0)


def test_unary_negation_simple():
    assert evaluate("-3 + 5") == pytest.approx(2.0)


def test_unary_negation_in_parentheses():
    assert evaluate("-(3 + 5)") == pytest.approx(-8.0)


def test_unary_negation_with_multiplication():
    assert evaluate("3 * -2") == pytest.approx(-6.0)


def test_floating_point_operands():
    assert evaluate("1.5 + 2.5") == pytest.approx(4.0)
    assert evaluate("3.0 * 2.0") == pytest.approx(6.0)


def test_single_number():
    assert evaluate("42") == pytest.approx(42.0)
    assert evaluate("-7") == pytest.approx(-7.0)


def test_whitespace_tolerance():
    assert evaluate("  3  +  4  ") == pytest.approx(7.0)


def test_division_resulting_in_float():
    assert evaluate("7 / 2") == pytest.approx(3.5)


def test_complex_expression():
    # 3 + 4 * 2 / (1 - 5) = 3 + 8 / (-4) = 3 + (-2) = 1
    assert evaluate("3 + 4 * 2 / ( 1 - 5 )") == pytest.approx(1.0)


def test_empty_expression_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")
    with pytest.raises(ValueError):
        evaluate("   ")


def test_invalid_characters_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("3 + 4 @ 2")
    with pytest.raises(ValueError):
        evaluate("3 ^ 2")


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")
    with pytest.raises(ZeroDivisionError):
        evaluate("5 / (3 - 3)")
