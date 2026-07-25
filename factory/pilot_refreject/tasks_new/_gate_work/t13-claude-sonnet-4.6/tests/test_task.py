import pytest
from solution import evaluate


def test_simple_addition():
    assert evaluate("3 + 4") == pytest.approx(7.0)


def test_left_associative_subtraction():
    assert evaluate("10 - 3 - 2") == pytest.approx(5.0)


def test_precedence_mul_over_add():
    assert evaluate("2 + 3 * 4") == pytest.approx(14.0)


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == pytest.approx(20.0)


def test_left_associative_division():
    assert evaluate("10 / 2 / 5") == pytest.approx(1.0)


def test_decimal_operand():
    assert evaluate("3.5 * 2") == pytest.approx(7.0)


def test_unary_negation_on_number():
    assert evaluate("-3 + 10") == pytest.approx(7.0)


def test_unary_negation_on_parenthesized_expression():
    assert evaluate("-(2 + 3)") == pytest.approx(-5.0)


def test_whitespace_handling():
    assert evaluate("  6  *  7  ") == pytest.approx(42.0)


def test_nested_parentheses():
    assert evaluate("2 * (3 + (4 - 1))") == pytest.approx(12.0)


def test_single_number():
    assert evaluate("100") == pytest.approx(100.0)


def test_double_unary_negation():
    assert evaluate("-(-3)") == pytest.approx(3.0)


def test_mixed_operators_precedence():
    assert evaluate("1 + 2 * 3 - 4 / 2") == pytest.approx(5.0)


def test_unary_minus_after_binary_operator():
    assert evaluate("2 + 3 * -4") == pytest.approx(-10.0)


def test_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")


def test_whitespace_only_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("   ")


def test_trailing_operator_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("2 +")


def test_unmatched_parenthesis_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("(2 + 3")
