# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a simple arithmetic expression string and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Syntax

- **Operands**: Non-negative integer literals and non-negative decimal literals (e.g., `3`, `42`, `3.14`, `0.5`).
- **Operators**: `+` (addition), `-` (subtraction), `*` (multiplication), `/` (division).
- **Parentheses**: `(` and `)` for grouping, which override normal precedence.
- **Whitespace**: Any amount of whitespace (spaces, tabs) may appear between tokens and must be ignored.
- **Unary negation**: A leading `-` sign directly before a number or `(` is supported (e.g., `-3`, `-3.14`, `-(2+3)`).

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`.
- All operators are **left-associative**.
- Parentheses override precedence in the standard way.

## Behavioral Requirements

1. `evaluate("3 + 4")` → `7.0`
2. `evaluate("10 - 3 - 2")` → `5.0` (left-associative subtraction)
3. `evaluate("2 + 3 * 4")` → `14.0` (multiplication before addition)
4. `evaluate("(2 + 3) * 4")` → `20.0` (parentheses override precedence)
5. `evaluate("10 / 2 / 5")` → `1.0` (left-associative division)
6. `evaluate("3.5 * 2")` → `7.0` (decimal operands)
7. `evaluate("-3 + 10")` → `7.0` (unary negation on a number)
8. `evaluate("-(2 + 3)")` → `-5.0` (unary negation on a parenthesized expression)
9. `evaluate("  6  *  7  ")` → `42.0` (leading/trailing/internal whitespace)
10. `evaluate("2 * (3 + (4 - 1))")` → `12.0` (nested parentheses)
11. `evaluate("0.1 + 0.2")` → approximately `0.3` (result within `1e-9` of `0.3`)
12. `evaluate("100")` → `100.0` (single number, no operator)
13. `evaluate("-(-3)")` → `3.0` (double unary negation)
14. `evaluate("1 + 2 * 3 - 4 / 2")` → `5.0` (mixed operators, precedence)
15. Calling `evaluate("")` (empty string) raises `ValueError`.
16. Calling `evaluate("2 +")` (incomplete expression) raises `ValueError`.
17. Calling `evaluate("(2 + 3")` (unmatched parenthesis) raises `ValueError`.
18. `evaluate("2 + 3 * -4")` → `-10.0` (unary minus after binary operator)

## Error Handling

- Raise `ValueError` with a descriptive message for any of the following:
  - Empty or whitespace-only input string.
  - Malformed expressions (e.g., trailing operator, missing operand).
  - Unmatched parentheses.
  - Any unrecognized character.

## Return Type

Always return a `float` (even when the result is a whole number).
