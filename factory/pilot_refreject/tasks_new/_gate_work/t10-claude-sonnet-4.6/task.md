# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a simple arithmetic expression string containing integers and/or floating-point numbers, the four basic operators (`+`, `-`, `*`, `/`), and parentheses. The expression may contain arbitrary whitespace between tokens.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Behavioral Requirements

1. **Basic arithmetic**: The function must correctly evaluate expressions involving `+`, `-`, `*`, and `/` with standard operator precedence (`*` and `/` before `+` and `-`).

2. **Operator precedence**: Multiplication and division must be performed before addition and subtraction. For example, `"2 + 3 * 4"` evaluates to `14.0`, not `20.0`.

3. **Left-to-right associativity**: Operators of the same precedence are evaluated left to right. For example, `"10 - 3 - 2"` evaluates to `5.0`, and `"8 / 4 / 2"` evaluates to `1.0`.

4. **Parentheses**: Parenthesized sub-expressions must be evaluated first, overriding default precedence. For example, `"(2 + 3) * 4"` evaluates to `20.0`.

5. **Nested parentheses**: Arbitrarily deeply nested parentheses must be handled. For example, `"((2 + 3) * (1 + 1))"` evaluates to `10.0`.

6. **Whitespace**: Any amount of whitespace (spaces, tabs) between tokens is allowed and must be ignored. `" 3 + 4 "` evaluates to `7.0`.

7. **Floating-point numbers**: The expression may contain floating-point literals (e.g., `"1.5 * 2"` evaluates to `3.0`).

8. **Unary negation**: A leading minus sign on a number (at the start of the expression or immediately after an opening parenthesis) must be treated as a unary negation. For example, `"-3 + 5"` evaluates to `2.0` and `"(-3 * 2)"` evaluates to `-6.0`.

9. **Division**: Division always produces a float result. `"7 / 2"` evaluates to `3.5`.

10. **Division by zero**: If the expression results in a division by zero, the function must raise a `ZeroDivisionError`.

11. **Invalid expression**: If the expression is malformed (e.g., unmatched parentheses, unknown characters, empty string, or missing operands), the function must raise a `ValueError`.

12. **Single number**: An expression consisting of a single number (possibly with unary minus) must be evaluated correctly. `"42"` evaluates to `42.0` and `"-7"` evaluates to `-7.0`.

13. **Return type**: The function always returns a `float` (when no exception is raised).

## Error Behavior

- Raise `ZeroDivisionError` for division by zero.
- Raise `ValueError` for any malformed or empty expression.

## Examples

```python
evaluate("2 + 3 * 4")        # → 14.0
evaluate("(2 + 3) * 4")      # → 20.0
evaluate("10 - 3 - 2")       # → 5.0
evaluate("8 / 4 / 2")        # → 1.0
evaluate("-3 + 5")            # → 2.0
evaluate("1.5 * 2")           # → 3.0
evaluate("7 / 2")             # → 3.5
evaluate("((2+3)*(1+1))")     # → 10.0
evaluate("42")                # → 42.0
```
