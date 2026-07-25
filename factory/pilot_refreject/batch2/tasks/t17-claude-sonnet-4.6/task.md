# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression)` that takes a string containing a simple arithmetic expression and returns its numeric result as a Python `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Operations

The expression may contain:
- **Integer and decimal literals** (e.g., `3`, `42`, `3.14`, `0.5`)
- **Binary operators**: `+`, `-`, `*`, `/` (standard arithmetic)
- **Unary negation**: a leading `-` sign before a number or sub-expression (e.g., `-3 + 5`, `-(2 + 3)`)
- **Parentheses**: for grouping (e.g., `(2 + 3) * 4`)
- **Whitespace**: arbitrary spaces between tokens are allowed and must be ignored

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`
- All binary operators are **left-associative**
- Parentheses override precedence in the standard way

## Behavioral Requirements

1. **Basic arithmetic**: `evaluate("1 + 2")` → `3.0`, `evaluate("10 - 4")` → `6.0`, `evaluate("3 * 4")` → `12.0`, `evaluate("8 / 2")` → `4.0`
2. **Operator precedence**: `evaluate("2 + 3 * 4")` → `14.0` (multiplication before addition)
3. **Left-associativity**: `evaluate("10 - 3 - 2")` → `5.0` (not `9.0`)
4. **Parentheses override precedence**: `evaluate("(2 + 3) * 4")` → `20.0`
5. **Nested parentheses**: `evaluate("((2 + 3) * (1 + 1))")` → `10.0`
6. **Unary negation at the start**: `evaluate("-3 + 5")` → `2.0`
7. **Unary negation with parentheses**: `evaluate("-(2 + 3)")` → `-5.0`
8. **Decimal numbers**: `evaluate("1.5 * 2")` → `3.0`
9. **Whitespace handling**: `evaluate("  2  +  3  ")` → `5.0` (leading/trailing/internal spaces ignored)
10. **Division producing a float**: `evaluate("7 / 2")` → `3.5`
11. **Chained operations with mixed precedence**: `evaluate("2 + 3 * 4 - 1")` → `13.0`
12. **Single number**: `evaluate("42")` → `42.0`, `evaluate("-7")` → `-7.0`
13. **Division by zero**: raise `ZeroDivisionError`
14. **Empty or whitespace-only string**: raise `ValueError`
15. **Unary negation inside parentheses**: `evaluate("5 * (-3 + 1)")` → `-10.0`

## Return Type

Always returns a `float`. Integer results such as `3 + 4` must be returned as `7.0`, not `7`.

## Error Behavior

- If the expression string is empty or contains only whitespace, raise `ValueError`.
- If the expression contains a division by zero, raise `ZeroDivisionError`.
- You do NOT need to handle malformed expressions (e.g., missing operands, unknown characters) gracefully; behavior in those cases is undefined.
