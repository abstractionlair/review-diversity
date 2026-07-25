import pytest
from solution import evaluate


def test_basic_addition():
    assert evaluate("3 + 4") == pytest.approx(7.0)


def test_basic_subtraction():
    assert evaluate("10 - 2.5") == pytest.approx(7.5)


def test_basic_multiplication():
    assert evaluate("3 * 4") == pytest.approx(12.0)


def test_basic_division():
    assert evaluate("8 / 4") == pytest.approx(2.0)


def test_operator_precedence_mul_over_add():
    # 2 + 3*4 = 2 + 12 = 14, not (2+3)*4 = 20
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_operator_precedence_div_over_sub():
    # 10 - 6/2 = 10 - 3 = 7
    assert evaluate("10 - 6 / 2") == pytest.approx(7.0)


def test_left_associativity_subtraction():
    # 10 - 3 - 2 = (10-3) - 2 = 5, not 10 - (3-2) = 9
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_left_associativity_division():
    # 12 / 4 / 3 = (12/4) / 3 = 1, not 12 / (4/3) = 9
    assert evaluate("12 / 4 / 3") == pytest.approx(1.0)


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == pytest.approx(10.0)


def test_unary_negation_at_start():
    assert evaluate("-3 + 5") == pytest.approx(2.0)


def test_unary_negation_inside_parentheses():
    assert evaluate("(-3 + 5)") == pytest.approx(2.0)


def test_unary_negation_of_parenthesized_expr():
    assert evaluate("-(3 + 2)") == pytest.approx(-5.0)


def test_single_number():
    assert evaluate("42") == pytest.approx(42.0)


def test_single_negative_number():
    assert evaluate("-7") == pytest.approx(-7.0)


def test_whitespace_tolerance():
    assert evaluate("  3  +  4  ") == pytest.approx(7.0)
    assert evaluate("\t3\t*\t4\t") == pytest.approx(12.0)


def test_floating_point_literals():
    assert evaluate(".5 + .5") == pytest.approx(1.0)
    assert evaluate("1.5 * 2") == pytest.approx(3.0)
    assert evaluate("10. - 0.5") == pytest.approx(9.5)


def test_chained_operations():
    assert evaluate("1 + 2 + 3 + 4 + 5") == pytest.approx(15.0)
    assert evaluate("2 * 3 * 4") == pytest.approx(24.0)


def test_complex_expression():
    # 3 + 4 * 2 / (1 - 5) = 3 + 8 / (-4) = 3 + (-2) = 1
    assert evaluate("3 + 4 * 2 / (1 - 5)") == pytest.approx(1.0)


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")


def test_division_by_zero_expression_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("5 / (3 - 3)")


def test_invalid_unbalanced_parens_raises():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")


def test_invalid_extra_closing_paren_raises():
    with pytest.raises(ValueError):
        evaluate("1 + 2)")


def test_invalid_unknown_character_raises():
    with pytest.raises(ValueError):
        evaluate("1 + 2 @ 3")


def test_invalid_trailing_operator_raises():
    with pytest.raises(ValueError):
        evaluate("3 +")


def test_invalid_consecutive_operators_raises():
    with pytest.raises(ValueError):
        evaluate("3 ++ 4")


def test_returns_float():
    result = evaluate("6 / 2")
    assert isinstance(result, float)
    result2 = evaluate("4")
    assert isinstance(result2, float)
