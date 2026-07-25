# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Syntax

The expression may contain:
- **Integer and decimal literals** (e.g., `3`, `42`, `3.14`, `.5`, `0.001`)
- **Four binary operators**: `+`, `-`, `*`, `/`
- **Unary negation**: a `-` sign immediately preceding a number or parenthesized sub-expression (e.g., `-3`, `-(2+1)`)
- **Parentheses** for grouping (arbitrarily nested)
- **Whitespace** (spaces and tabs) anywhere between tokens — whitespace is ignored

## Operator Precedence and Associativity

Standard arithmetic rules apply:
- `*` and `/` have higher precedence than `+` and `-`
- All operators are **left-associative**
- Parentheses override precedence

## Behavioral Requirements

1. **Basic arithmetic**: `evaluate("1 + 2")` → `3.0`, `evaluate("10 - 3")` → `7.0`, `evaluate("3 * 4")` → `12.0`, `evaluate("8 / 4")` → `2.0`
2. **Operator precedence**: `evaluate("2 + 3 * 4")` → `14.0` (multiplication before addition)
3. **Left-associativity**: `evaluate("10 - 3 - 2")` → `5.0` (not `9.0`)
4. **Parentheses**: `evaluate("(2 + 3) * 4")` → `20.0`
5. **Unary negation at the start**: `evaluate("-3 + 1")` → `-2.0`
6. **Unary negation after an operator**: `evaluate("5 * -2")` → `-10.0`
7. **Unary negation on a parenthesized group**: `evaluate("-(3 + 2)")` → `-5.0`
8. **Nested parentheses**: `evaluate("((2 + 3) * (1 + 1))")` → `10.0`
9. **Decimal literals**: `evaluate("1.5 + 2.5")` → `4.0`, `evaluate(".5 * 2")` → `1.0`
10. **Whitespace handling**: expressions with extra spaces/tabs evaluate correctly
11. **Single number**: `evaluate("42")` → `42.0`, `evaluate("-7")` → `-7.0`
12. **Division producing a float**: `evaluate("7 / 2")` → `3.5`
13. **Division by zero**: `evaluate("1 / 0")` raises `ZeroDivisionError`
14. **Invalid expression**: calling `evaluate` with a malformed expression (e.g., `evaluate("2 ++ 3")`, `evaluate("")`, `evaluate("(1 + 2")`) raises `ValueError`
15. **Chained operations with mixed precedence**: `evaluate("2 + 3 * 4 - 1")` → `13.0`

## Error Behavior

- **`ZeroDivisionError`**: raised when a division by zero occurs during evaluation.
- **`ValueError`**: raised for any syntactically invalid expression, including:
  - Empty string (after stripping whitespace)
  - Mismatched parentheses
  - Consecutive operators (e.g., `2 ++ 3`)
  - Trailing or leading operators (e.g., `+ 3`, `3 +`)
  - Any unrecognized characters

## Return Type

Always returns a `float`.
