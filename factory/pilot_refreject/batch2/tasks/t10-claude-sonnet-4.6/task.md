# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression, returning the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Syntax

- **Operands**: Integer and decimal literals (e.g., `3`, `42`, `3.14`, `0.5`).
- **Operators**: `+` (addition), `-` (subtraction), `*` (multiplication), `/` (division).
- **Parentheses**: `(` and `)` for grouping, which override default precedence.
- **Whitespace**: Any amount of whitespace (spaces, tabs) may appear between tokens and must be ignored.
- **Unary minus**: A leading `-` sign directly before a number or `(` is supported (e.g., `-3`, `-(2+1)`).

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`.
- All binary operators are **left-associative**.
- Parentheses override precedence in the standard way.

## Behavioral Requirements

1. **Basic addition**: `evaluate("1 + 2")` → `3.0`
2. **Basic subtraction**: `evaluate("10 - 3")` → `7.0`
3. **Basic multiplication**: `evaluate("4 * 5")` → `20.0`
4. **Basic division**: `evaluate("9 / 2")` → `4.5`
5. **Operator precedence**: `evaluate("2 + 3 * 4")` → `14.0` (multiplication before addition).
6. **Left-associativity**: `evaluate("10 - 3 - 2")` → `5.0` (not `9.0`).
7. **Parentheses override precedence**: `evaluate("(2 + 3) * 4")` → `20.0`.
8. **Nested parentheses**: `evaluate("((2 + 3) * (1 + 1))")` → `10.0`.
9. **Unary minus on a number**: `evaluate("-3 + 5")` → `2.0`.
10. **Unary minus on a parenthesized expression**: `evaluate("-(3 + 2)")` → `-5.0`.
11. **Decimal operands**: `evaluate("1.5 * 2")` → `3.0`.
12. **Whitespace handling**: `evaluate("  1  +  2  ")` → `3.0`; expressions with no spaces also work: `evaluate("1+2")` → `3.0`.
13. **Division resulting in float**: `evaluate("7 / 2")` → `3.5`.
14. **Mixed precedence with parentheses**: `evaluate("2 * (3 + 4) / 7")` → `2.0`.
15. **Chained multiplications**: `evaluate("2 * 3 * 4")` → `24.0`.
16. **Unary minus followed by multiplication**: `evaluate("-2 * 3")` → `-6.0`.
17. **Division by zero**: Raises `ZeroDivisionError`.
18. **Invalid expression** (e.g., empty string `""`, or a string with no valid tokens such as `"abc"`): Raises `ValueError`.
19. **Single number**: `evaluate("42")` → `42.0`; `evaluate("3.14")` → `3.14`.
20. **Unary minus on a single number**: `evaluate("-7")` → `-7.0`.

## Error Behavior

- Raise `ZeroDivisionError` when a division by zero is attempted.
- Raise `ValueError` for any malformed or empty expression (no valid tokens, mismatched parentheses, missing operands, etc.).

## Notes

- The return type is always `float`.
- You may assume the expression contains only ASCII characters.
- You do not need to support unary `+`.
