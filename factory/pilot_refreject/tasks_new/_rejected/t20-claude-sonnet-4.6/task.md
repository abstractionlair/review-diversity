# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns its numeric result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Syntax

- **Operands**: Integer and floating-point numeric literals (e.g., `3`, `42`, `3.14`, `0.5`).
- **Operators**: `+` (addition), `-` (subtraction), `*` (multiplication), `/` (division).
- **Parentheses**: `(` and `)` for grouping sub-expressions.
- **Whitespace**: Any amount of whitespace (spaces, tabs) may appear between tokens; it must be ignored.
- **Unary minus**: A leading `-` sign may appear before a number or a parenthesized sub-expression (e.g., `-3`, `-(2+1)`).

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`.
- All four operators are **left-associative**.
- Parentheses override precedence in the standard way.

## Return Type

Always return a `float`, even when the mathematical result is a whole number (e.g., `evaluate("2 + 3")` returns `5.0`).

## Error Behavior

- Raise `ValueError` with a non-empty message for any of the following:
  - Empty or whitespace-only input string.
  - Unbalanced parentheses (too many opening or too many closing).
  - An operator without a right-hand operand (e.g., `"3 +"`).
  - An operator without a left-hand operand in a binary context (e.g., `"* 3"`).
  - Division by zero (e.g., `"6 / 0"`).
  - Any unrecognized character in the expression.

## Behavioral Requirements

1. `evaluate("2 + 3")` → `5.0`
2. `evaluate("10 - 3 - 2")` → `5.0` (left-associative subtraction)
3. `evaluate("2 + 3 * 4")` → `14.0` (multiplication before addition)
4. `evaluate("(2 + 3) * 4")` → `20.0` (parentheses override precedence)
5. `evaluate("10 / 4")` → `2.5` (true division)
6. `evaluate("-3 + 5")` → `2.0` (unary minus on a literal)
7. `evaluate("-(2 + 3)")` → `-5.0` (unary minus on a parenthesized group)
8. `evaluate("  6  *  7  ")` → `42.0` (whitespace is ignored)
9. `evaluate("((2 + 3) * (4 - 1))")` → `15.0` (nested parentheses)
10. `evaluate("1.5 + 2.5")` → `4.0` (floating-point literals)
11. `evaluate("3 * -2")` → `-6.0` (unary minus after a binary operator)
12. `evaluate("")` raises `ValueError` (empty input)
13. `evaluate("   ")` raises `ValueError` (whitespace-only input)
14. `evaluate("(1 + 2")` raises `ValueError` (unbalanced opening parenthesis)
15. `evaluate("1 + 2)")` raises `ValueError` (unbalanced closing parenthesis)
16. `evaluate("6 / 0")` raises `ValueError` (division by zero)
17. `evaluate("3 +")` raises `ValueError` (missing right operand)
18. `evaluate("* 3")` raises `ValueError` (missing left operand at start)
19. `evaluate("1 @ 2")` raises `ValueError` (unrecognized character)
20. `evaluate("2 * (3 + 4) / 7")` → `2.0` (combined operations, left-to-right)
