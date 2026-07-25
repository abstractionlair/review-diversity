import pytest
from solution import evaluate


def test_basic_addition():
    assert evaluate("3 + 4") == pytest.approx(7.0)


def test_basic_multiplication():
    assert evaluate("3 * 4") == pytest.approx(12.0)


def test_operator_precedence_mul_over_add():
    # 2 + 3 * 4 should be 14, not 20
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_operator_precedence_with_parentheses():
    # Parentheses override precedence
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_left_to_right_subtraction():
    # 10 - 3 - 2 = (10 - 3) - 2 = 5, not 10 - (3 - 2) = 9
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_left_to_right_division():
    # 8 / 4 / 2 = (8 / 4) / 2 = 1, not 8 / (4 / 2) = 4
    assert evaluate("8 / 4 / 2") == pytest.approx(1.0)


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == pytest.approx(10.0)


def test_whitespace_ignored():
    assert evaluate("  3  +   4  ") == pytest.approx(7.0)


def test_floating_point_numbers():
    assert evaluate("1.5 * 2") == pytest.approx(3.0)


def test_division_produces_float():
    result = evaluate("7 / 2")
    assert result == pytest.approx(3.5)
    assert isinstance(result, float)


def test_unary_negation_at_start():
    assert evaluate("-3 + 5") == pytest.approx(2.0)


def test_unary_negation_inside_parentheses():
    assert evaluate("(-3 * 2)") == pytest.approx(-6.0)


def test_single_number():
    assert evaluate("42") == pytest.approx(42.0)
    assert evaluate("-7") == pytest.approx(-7.0)


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("5 / 0")


def test_invalid_expression_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")
    with pytest.raises(ValueError):
        evaluate("(2 + 3")
    with pytest.raises(ValueError):
        evaluate("2 + + 3")
