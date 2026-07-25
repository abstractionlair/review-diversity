import pytest
from solution import evaluate


def test_simple_addition():
    assert evaluate("3 + 4") == 7.0


def test_left_associative_subtraction():
    assert evaluate("10 - 3 - 2") == 5.0


def test_operator_precedence_mul_before_add():
    assert evaluate("2 + 3 * 4") == 14.0


def test_parentheses_override_precedence():
    assert evaluate("(2 + 3) * 4") == 20.0


def test_left_associative_division():
    assert evaluate("8 / 2 / 2") == 2.0


def test_unary_minus_at_start():
    assert evaluate("-3 + 5") == 2.0


def test_unary_minus_after_open_paren():
    assert evaluate("(-3 + 5) * 2") == 4.0


def test_unary_minus_on_parenthesised_expression():
    assert evaluate("-(3 + 2)") == -5.0


def test_floating_point_operand():
    assert evaluate("3.5 * 2") == 7.0


def test_whitespace_around_single_number():
    assert evaluate("  7  ") == 7.0


def test_nested_parentheses():
    assert evaluate("1 + (2 * (3 + 4))") == 15.0


def test_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("")


def test_whitespace_only_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("   ")


def test_unmatched_open_paren_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("(1 + 2")


def test_unmatched_close_paren_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 + 2)")


def test_division_by_zero_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 / 0")


def test_unknown_character_raises_value_error():
    with pytest.raises(ValueError):
        evaluate("1 + 2 @ 3")


def test_returns_float():
    result = evaluate("2 + 3")
    assert isinstance(result, float)


def test_floating_point_addition():
    result = evaluate("0.1 + 0.2")
    assert abs(result - 0.3) < 1e-9
