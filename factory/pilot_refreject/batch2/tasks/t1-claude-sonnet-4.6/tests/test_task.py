import pytest
from solution import evaluate


def test_basic_addition():
    assert evaluate("1 + 2") == pytest.approx(3.0)


def test_basic_subtraction_left_associative():
    # 10 - 3 - 2 must be (10 - 3) - 2 = 5, not 10 - (3 - 2) = 9
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_basic_multiplication():
    assert evaluate("2 * 3") == pytest.approx(6.0)


def test_basic_division():
    assert evaluate("10 / 4") == pytest.approx(2.5)


def test_operator_precedence_mul_over_add():
    # 2 + 3 * 4 = 2 + 12 = 14, not (2+3)*4 = 20
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_operator_precedence_mul_over_sub():
    assert evaluate("10 - 2 * 3") == pytest.approx(4.0)


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == pytest.approx(10.0)


def test_unary_minus_on_number():
    assert evaluate("-3 + 5") == pytest.approx(2.0)


def test_unary_minus_on_parenthesized_expression():
    assert evaluate("-(2 + 3)") == pytest.approx(-5.0)


def test_floating_point_numbers():
    assert evaluate("1.5 * 2") == pytest.approx(3.0)
    assert evaluate(".5 + .5") == pytest.approx(1.0)


def test_whitespace_handling():
    assert evaluate("  1  +  2  ") == pytest.approx(3.0)


def test_single_number():
    assert evaluate("42") == pytest.approx(42.0)
    assert evaluate("-7") == pytest.approx(-7.0)


def test_chained_division_left_associative():
    # 100 / 10 / 2 = (100/10)/2 = 10/2 = 5, not 100/(10/2) = 20
    assert evaluate("100 / 10 / 2") == pytest.approx(5.0)


def test_mixed_operations():
    # 3 + 4 * 2 / (1 - 5) = 3 + 8 / (-4) = 3 + (-2) = 1
    assert evaluate("3 + 4 * 2 / (1 - 5)") == pytest.approx(1.0)


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")


def test_empty_expression_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")


def test_malformed_expression_trailing_operator_raises():
    with pytest.raises(ValueError):
        evaluate("1 +")


def test_malformed_expression_unclosed_paren_raises():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")
