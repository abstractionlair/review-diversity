import pytest
from solution import evaluate


def test_basic_addition():
    assert evaluate("1 + 2") == pytest.approx(3.0)


def test_basic_subtraction():
    assert evaluate("10 - 3") == pytest.approx(7.0)


def test_basic_multiplication():
    assert evaluate("4 * 5") == pytest.approx(20.0)


def test_basic_division():
    assert evaluate("9 / 2") == pytest.approx(4.5)


def test_operator_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == pytest.approx(10.0)


def test_unary_minus_on_number():
    assert evaluate("-3 + 5") == pytest.approx(2.0)


def test_unary_minus_on_parenthesized_expression():
    assert evaluate("-(3 + 2)") == pytest.approx(-5.0)


def test_decimal_operands():
    assert evaluate("1.5 * 2") == pytest.approx(3.0)


def test_whitespace_handling():
    assert evaluate("  1  +  2  ") == pytest.approx(3.0)
    assert evaluate("1+2") == pytest.approx(3.0)


def test_division_resulting_in_float():
    assert evaluate("7 / 2") == pytest.approx(3.5)


def test_mixed_precedence_with_parentheses():
    assert evaluate("2 * (3 + 4) / 7") == pytest.approx(2.0)


def test_chained_multiplications():
    assert evaluate("2 * 3 * 4") == pytest.approx(24.0)


def test_unary_minus_followed_by_multiplication():
    assert evaluate("-2 * 3") == pytest.approx(-6.0)


def test_single_number_integer():
    assert evaluate("42") == pytest.approx(42.0)


def test_single_number_decimal():
    assert evaluate("3.14") == pytest.approx(3.14)


def test_single_unary_minus_number():
    assert evaluate("-7") == pytest.approx(-7.0)


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")


def test_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")


def test_invalid_expression_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("abc")


def test_mismatched_parentheses_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")
