# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression. The expression may contain integers, floating-point numbers, the four basic operators (`+`, `-`, `*`, `/`), and parentheses. Whitespace between tokens is allowed and should be ignored.

## Function Signature

```python
def evaluate(expression: str) -> float:
    ...
```

## Supported Syntax

- **Numbers**: integers (e.g. `42`) and floating-point literals (e.g. `3.14`).
- **Operators**: `+` (addition), `-` (subtraction), `*` (multiplication), `/` (division).
- **Parentheses**: `(` and `)` for grouping; may be nested arbitrarily.
- **Unary minus**: A leading `-` at the start of the expression or immediately after an opening parenthesis is treated as unary negation. For example, `"-3"` evaluates to `-3.0`, and `"(-3 + 5)"` evaluates to `2.0`.
- **Whitespace**: spaces (and only spaces) may appear between any two tokens and must be ignored.

## Return Type

Always return a `float`. Even if the result is a whole number, return it as a `float` (e.g. `evaluate("2 + 3")` returns `5.0`).

## Operator Precedence and Associativity

Standard mathematical precedence applies:
1. Parenthesised sub-expressions are evaluated first.
2. `*` and `/` have higher precedence than `+` and `-`.
3. All operators are **left-associative** (i.e. `8 / 2 / 2` → `2.0`, not `8.0`).

## Error Behavior

Raise `ValueError` with a non-empty message in each of the following cases:
- The expression string is empty or contains only whitespace.
- The expression contains an unmatched parenthesis (either `(` without `)` or `)` without `(`).
- The expression contains an invalid/unknown character (anything other than digits, `.`, `+`, `-`, `*`, `/`, `(`, `)`, and space).
- Division by zero: raise `ValueError` (not `ZeroDivisionError`).

## Behavioral Requirements

1. `evaluate("3 + 4")` → `7.0`
2. `evaluate("10 - 3 - 2")` → `5.0` (left-associativity of subtraction)
3. `evaluate("2 + 3 * 4")` → `14.0` (multiplication before addition)
4. `evaluate("(2 + 3) * 4")` → `20.0` (parentheses override precedence)
5. `evaluate("8 / 2 / 2")` → `2.0` (left-associativity of division)
6. `evaluate("-3 + 5")` → `2.0` (unary minus at start)
7. `evaluate("(-3 + 5) * 2")` → `4.0` (unary minus after opening parenthesis)
8. `evaluate("3.5 * 2")` → `7.0` (floating-point operand)
9. `evaluate("  7  ")` → `7.0` (whitespace-only surrounding a single number)
10. `evaluate("")` → raises `ValueError` (empty string)
11. `evaluate("   ")` → raises `ValueError` (whitespace-only string)
12. `evaluate("(1 + 2")` → raises `ValueError` (unmatched open parenthesis)
13. `evaluate("1 + 2)")` → raises `ValueError` (unmatched close parenthesis)
14. `evaluate("1 / 0")` → raises `ValueError` (division by zero)
15. `evaluate("1 + 2 @ 3")` → raises `ValueError` (unknown character `@`)
16. `evaluate("-(3 + 2)")` → `-5.0` (unary minus applied to parenthesised sub-expression)
17. `evaluate("1 + (2 * (3 + 4))")` → `15.0` (nested parentheses)
18. `evaluate("0.1 + 0.2")` → approximately `0.3` (floating-point arithmetic; exact float result accepted)
