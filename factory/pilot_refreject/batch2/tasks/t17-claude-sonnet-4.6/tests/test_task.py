import pytest
from solution import evaluate


def test_basic_addition():
    assert evaluate("1 + 2") == 3.0


def test_basic_subtraction():
    assert evaluate("10 - 4") == 6.0


def test_basic_multiplication():
    assert evaluate("3 * 4") == 12.0


def test_basic_division():
    assert evaluate("8 / 2") == 4.0


def test_operator_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == 14.0


def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == 5.0


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == 20.0


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == 10.0


def test_unary_negation_at_start():
    assert evaluate("-3 + 5") == 2.0


def test_unary_negation_with_parentheses():
    assert evaluate("-(2 + 3)") == -5.0


def test_unary_negation_inside_parentheses():
    assert evaluate("5 * (-3 + 1)") == -10.0


def test_decimal_numbers():
    assert evaluate("1.5 * 2") == 3.0


def test_division_produces_float():
    assert evaluate("7 / 2") == 3.5


def test_whitespace_handling():
    assert evaluate("  2  +  3  ") == 5.0


def test_chained_mixed_precedence():
    assert evaluate("2 + 3 * 4 - 1") == 13.0


def test_single_number():
    assert evaluate("42") == 42.0


def test_single_negative_number():
    assert evaluate("-7") == -7.0


def test_return_type_is_float():
    result = evaluate("3 + 4")
    assert isinstance(result, float)


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")


def test_empty_string_raises():
    with pytest.raises(ValueError):
        evaluate("")


def test_whitespace_only_raises():
    with pytest.raises(ValueError):
        evaluate("   ")
