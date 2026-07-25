# Task: Tokenize and Evaluate Simple Arithmetic Expressions

## Overview

Implement a function `evaluate(expression: str) -> float` that tokenizes and evaluates a simple arithmetic expression string, respecting standard operator precedence and supporting parentheses.

## Function Signature

```python
def evaluate(expression: str) -> float:
    ...
```

## Supported Syntax

- **Operands**: integers and floating-point numbers (e.g., `3`, `3.14`, `0.5`).
- **Operators**: `+` (addition), `-` (subtraction), `*` (multiplication), `/` (division).
- **Parentheses**: `(` and `)` for grouping.
- **Whitespace**: any amount of whitespace may appear between tokens and must be ignored.
- **Unary minus**: a leading `-` (or a `-` immediately after an opening parenthesis or another operator) denotes negation, e.g., `-3`, `(-3 + 5)`, `4 * -2`.

## Return Type

Returns a `float`.

## Behavioral Requirements

1. **Basic arithmetic**: `evaluate("1 + 2")` → `3.0`, `evaluate("10 - 4")` → `6.0`, `evaluate("3 * 4")` → `12.0`, `evaluate("8 / 2")` → `4.0`.
2. **Operator precedence**: `*` and `/` bind more tightly than `+` and `-`. E.g., `evaluate("2 + 3 * 4")` → `14.0`.
3. **Left-to-right associativity**: operators of equal precedence are evaluated left to right. E.g., `evaluate("10 - 3 - 2")` → `5.0`, `evaluate("8 / 4 / 2")` → `1.0`.
4. **Parentheses override precedence**: `evaluate("(2 + 3) * 4")` → `20.0`.
5. **Nested parentheses**: `evaluate("((2 + 3) * (1 + 1))")` → `10.0`.
6. **Unary minus on a literal**: `evaluate("-3 + 5")` → `2.0`.
7. **Unary minus inside parentheses**: `evaluate("(-3 + 5)")` → `2.0`.
8. **Unary minus applied to a sub-expression**: `evaluate("-(3 + 2)")` → `-5.0`.
9. **Unary minus with multiplication**: `evaluate("4 * -2")` → `-8.0`.
10. **Floating-point operands**: `evaluate("1.5 + 2.5")` → `4.0`, `evaluate("0.1 * 10")` → `1.0` (within floating-point tolerance).
11. **Division producing a float**: `evaluate("7 / 2")` → `3.5`.
12. **Single number**: `evaluate("42")` → `42.0`, `evaluate("-7")` → `-7.0`.
13. **Whitespace handling**: extra spaces between all tokens must be ignored.
14. **Division by zero**: if the expression would divide by zero, raise `ZeroDivisionError`.
15. **Invalid expression**: if the expression string is empty or contains invalid characters, raise `ValueError`.

## Error Behavior

| Condition | Exception |
|---|---|
| Empty string `""` | `ValueError` |
| String with invalid characters (e.g., `"2 ^ 3"`) | `ValueError` |
| Division by zero (e.g., `"1 / 0"`) | `ZeroDivisionError` |
