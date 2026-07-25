# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
    ...
```

## Supported Syntax

- **Operands**: Integer or decimal literals (e.g., `3`, `42`, `3.14`, `0.5`).
- **Binary operators**: `+`, `-`, `*`, `/` with standard precedence (`*` and `/` before `+` and `-`).
- **Unary minus**: A leading `-` before a number or parenthesized sub-expression (e.g., `-3`, `-(2+1)`).
- **Parentheses**: Used to override precedence (may be nested).
- **Whitespace**: Spaces and tabs between tokens are allowed and must be ignored.

## Behavioral Requirements

1. **Basic arithmetic**: `"3 + 4"` → `7.0`, `"10 - 3"` → `7.0`, `"3 * 4"` → `12.0`, `"8 / 2"` → `4.0`.
2. **Operator precedence**: `*` and `/` bind tighter than `+` and `-`. `"2 + 3 * 4"` → `14.0`, `"10 - 2 * 3"` → `4.0`.
3. **Left-to-right associativity**: Operators of the same precedence evaluate left to right. `"10 - 3 - 2"` → `5.0`, `"8 / 2 / 2"` → `2.0`.
4. **Parentheses override precedence**: `"(2 + 3) * 4"` → `20.0`, `"2 * (3 + 4)"` → `14.0`.
5. **Nested parentheses**: `"((2 + 3) * (1 + 1))"` → `10.0`.
6. **Unary minus on a literal**: `"-3 + 5"` → `2.0`, `"-3 * -2"` → `6.0`.
7. **Unary minus on a parenthesized expression**: `"-(3 + 2)"` → `-5.0`, `"-(3 + 2) * 2"` → `-10.0`.
8. **Decimal literals**: `"1.5 * 2"` → `3.0`, `"0.1 + 0.2"` is approximately `0.3` (standard float arithmetic applies — no special rounding is required).
9. **Single operand**: `"42"` → `42.0`, `"-7"` → `-7.0`.
10. **Division produces a float**: `"7 / 2"` → `3.5`.
11. **Empty or whitespace-only string**: Raise `ValueError`.
12. **Mismatched parentheses**: Raise `ValueError` (e.g., `"(2 + 3"`, `"2 + 3)"`).
13. **Invalid characters**: Raise `ValueError` for expressions containing characters that are not digits, `.`, `+`, `-`, `*`, `/`, `(`, `)`, space, or tab.
14. **Division by zero**: Raise `ZeroDivisionError`.
15. **Consecutive operators without operand between them** (e.g., `"2 + * 3"`): Raise `ValueError`.

## Return Type

Always returns a `float` when successful.

## Errors

- `ValueError`: malformed expression (empty, invalid characters, mismatched parentheses, missing operands).
- `ZeroDivisionError`: division by zero.
