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


def test_operator_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == 14.0


def test_left_associativity_subtraction():
    assert evaluate("10 - 3 - 2") == 5.0


def test_left_associativity_division():
    assert evaluate("24 / 4 / 2") == 3.0


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == 20.0


def test_nested_parentheses():
    assert evaluate("((2 + 3) * (1 + 1))") == 10.0


def test_decimal_literals():
    assert evaluate("1.5 + 2.5") == 4.0


def test_mixed_precedence_with_parentheses():
    assert evaluate("2 * (3 + 4) - 1") == 13.0


def test_no_spaces():
    assert evaluate("3+4*2") == 11.0


def test_single_integer():
    assert evaluate("42") == 42.0


def test_single_decimal():
    assert abs(evaluate("3.14") - 3.14) < 1e-9


def test_empty_string_raises():
    with pytest.raises(ValueError, match="Empty expression"):
        evaluate("")


def test_whitespace_only_raises():
    with pytest.raises(ValueError, match="Empty expression"):
        evaluate("   ")


def test_invalid_character_raises():
    with pytest.raises(ValueError, match="Invalid character: \\^"):
        evaluate("3 ^ 2")


def test_mismatched_parentheses_raises():
    with pytest.raises(ValueError, match="Malformed expression"):
        evaluate("(1 + 2")


def test_consecutive_operators_raises():
    with pytest.raises(ValueError, match="Malformed expression"):
        evaluate("1 ++ 2")


def test_division_by_zero_raises():
    with pytest.raises(ZeroDivisionError):
        evaluate("1 / 0")


def test_complex_expression():
    result = evaluate("3.5 * 2 + (10 - 4) / 3")
    assert abs(result - 9.0) < 1e-9
