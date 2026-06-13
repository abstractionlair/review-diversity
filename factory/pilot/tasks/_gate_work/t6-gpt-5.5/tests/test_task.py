import pytest

from solution import evaluate_expression


def test_multiplication_has_higher_precedence_than_addition_and_subtraction():
    assert evaluate_expression("2 + 3 * 4 - 5") == 9


def test_parentheses_override_operator_precedence():
    assert evaluate_expression("(2 + 3) * (4 - 1)") == 15


def test_nested_parentheses_are_supported():
    assert evaluate_expression("((2 + (3 * (4 + 1))))") == 17


def test_whitespace_multidigit_numbers_and_leading_zeroes_are_supported():
    assert evaluate_expression("  0012 + 34 * 2  ") == 80


def test_binary_addition_and_subtraction_are_left_associative():
    assert evaluate_expression("20 - 5 - 3 + 1") == 13


def test_unary_signs_work_at_start_and_after_binary_operators():
    assert evaluate_expression("-2 * 3 + +4") == -2


def test_repeated_unary_signs_apply_to_parenthesized_expressions():
    assert evaluate_expression("- (2 + 3) * -- 4") == -20


@pytest.mark.parametrize("expr", ["", "   \t\n"])
def test_empty_or_whitespace_only_expression_raises_value_error(expr):
    with pytest.raises(ValueError):
        evaluate_expression(expr)


@pytest.mark.parametrize("expr", [None, 123])
def test_non_string_expression_raises_type_error(expr):
    with pytest.raises(TypeError):
        evaluate_expression(expr)


@pytest.mark.parametrize("expr", ["2 + a", "4 / 2"])
def test_unsupported_characters_raise_value_error(expr):
    with pytest.raises(ValueError):
        evaluate_expression(expr)


@pytest.mark.parametrize("expr", ["(1 + 2", "1 + 2)", "((3)"])
def test_mismatched_parentheses_raise_value_error(expr):
    with pytest.raises(ValueError):
        evaluate_expression(expr)


@pytest.mark.parametrize("expr", ["1 +", "* 2", "1 + * 2", "()"])
def test_missing_operands_and_empty_parentheses_raise_value_error(expr):
    with pytest.raises(ValueError):
        evaluate_expression(expr)


@pytest.mark.parametrize("expr", ["2(3 + 4)", "(1 + 2)(3 + 4)", "2 3"])
def test_implicit_multiplication_and_adjacent_primary_expressions_are_invalid(expr):
    with pytest.raises(ValueError):
        evaluate_expression(expr)
