# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression involving integers and/or floats, the four basic operators (`+`, `-`, `*`, `/`), and parentheses. The expression supports standard mathematical precedence rules (`*` and `/` before `+` and `-`), and parentheses can override precedence.

## Function Signature

```python
def evaluate(expression: str) -> float
```

### Parameters
- `expression` (`str`): A string representing an arithmetic expression.

### Return Type
- `float`: The numeric result of evaluating the expression.

## Behavioral Requirements

1. **Basic arithmetic**: Supports `+`, `-`, `*`, `/` on integer and floating-point literals.
2. **Operator precedence**: `*` and `/` bind more tightly than `+` and `-`. For example, `"2 + 3 * 4"` evaluates to `14.0`, not `20.0`.
3. **Parentheses**: Parentheses override precedence. For example, `"(2 + 3) * 4"` evaluates to `20.0`.
4. **Nested parentheses**: Arbitrarily deep nesting is supported, e.g. `"((2 + 3) * (1 + 1))"` evaluates to `10.0`.
5. **Whitespace**: Arbitrary whitespace (spaces, tabs) between tokens is ignored.
6. **Unary negation**: A leading `-` sign on a number (including inside parentheses) is supported. For example, `"-3 + 5"` evaluates to `2.0`, and `"(-3 * 2)"` evaluates to `-6.0`.
7. **Floating-point literals**: Decimal numbers such as `"1.5 * 2"` are supported and evaluate to `3.0`.
8. **Division**: `/` performs true (float) division. For example, `"7 / 2"` evaluates to `3.5`.
9. **Division by zero**: If the expression results in a division by zero, raise a `ZeroDivisionError`.
10. **Invalid expression**: If the expression is syntactically invalid (e.g. mismatched parentheses, unrecognized characters, empty string), raise a `ValueError`.
11. **Single number**: An expression containing only a single number (optionally with unary minus) is valid and returns that number as a float. For example, `"42"` evaluates to `42.0` and `"-7"` evaluates to `-7.0`.
12. **Chained same-precedence operators**: Operators of the same precedence are left-associative. For example, `"10 - 3 - 2"` evaluates to `5.0` (not `9.0`), and `"8 / 2 / 2"` evaluates to `2.0`.
13. **Unary negation after operator or open parenthesis**: A `-` immediately following an operator or `(` is treated as unary negation. For example, `"5 * -3"` evaluates to `-15.0`, and `"10 / -2"` evaluates to `-5.0`.
14. **Result is always `float`**: The return type is always `float`, even when the mathematical result is a whole number.

## Error Handling

- Raise `ZeroDivisionError` (with any message) when division by zero occurs.
- Raise `ValueError` (with any message) for any syntactically invalid input, including:
  - Empty string or whitespace-only string.
  - Unmatched parentheses.
  - Consecutive operators without operands (e.g. `"2 ++ 3"`).
  - Unrecognized characters (e.g. `"2 ^ 3"`).
