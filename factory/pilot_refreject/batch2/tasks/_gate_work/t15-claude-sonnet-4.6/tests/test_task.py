import pytest
from solution import evaluate


def test_basic_addition():
    assert evaluate("1 + 2") == 3.0


def test_basic_subtraction():
    assert evaluate("10 - 3") == 7.0


def test_basic_multiplication():
    assert evaluate("3 * 4") == 12.0


def test_basic_division():
    assert evaluate("8 / 2") == 4.0


def test_operator_precedence_mul_before_add():
    assert evaluate("2 + 3 * 4") == 14.0


def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == 5.0


def test_left_associativity_division():
    assert evaluate("16 / 4 / 2") == 2.0


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == 20.0


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == 10.0


def test_unary_minus_literal():
    assert evaluate("-5") == -5.0


def test_unary_minus_in_expression():
    assert evaluate("-5 + 3") == -2.0


def test_unary_minus_on_parenthesized_expression():
    assert evaluate("-(3 + 2)") == -5.0


def test_unary_minus_after_binary_operator():
    assert evaluate("3 * -2") == -6.0


def test_double_unary_minus_via_subtraction():
    assert evaluate("10 - -3") == 13.0


def test_decimal_literals():
    assert evaluate("1.5 * 2") == 3.0


def test_decimal_leading_dot():
    assert evaluate(".5 + .5") == 1.0


def test_decimal_trailing_dot():
    assert evaluate("2.") == 2.0


def test_whitespace_ignored():
    assert evaluate("  3  +  4  ") == 7.0


def test_single_number():
    assert evaluate("42") == 42.0


def test_single_number_whitespace():
    assert evaluate("  7  ") == 7.0


def test_division_non_integer():
    assert evaluate("1 / 4") == 0.25


def test_complex_combined_expression():
    result = evaluate("3 + 4 * 2 / ( 1 - 5 )")
    assert abs(result - 1.0) < 1e-9


def test_return_type_is_float():
    result = evaluate("2 + 2")
    assert isinstance(result, float)
    assert result == 4.0


def test_invalid_empty_string():
    with pytest.raises(ValueError):
        evaluate("")


def test_invalid_unmatched_parenthesis():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")


def test_invalid_character():
    with pytest.raises(ValueError):
        evaluate("1 $ 2")


def test_division_by_zero():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")
