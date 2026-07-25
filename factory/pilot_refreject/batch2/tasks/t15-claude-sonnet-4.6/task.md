# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression, and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
    ...
```

## Supported Syntax

The expression may contain:
- **Integer and decimal literals** (e.g., `3`, `3.14`, `.5`, `10.`)
- **The four binary operators**: `+`, `-`, `*`, `/`
- **Unary minus** (e.g., `-3`, `-(2+1)`)
- **Parentheses** for grouping (may be nested arbitrarily)
- **Whitespace** (spaces and tabs) anywhere between tokens — whitespace is ignored

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`
- All binary operators are **left-associative**
- Unary minus has higher precedence than binary operators (binds tightly to its operand)

## Return Type

Always return a Python `float`.

## Behavioral Requirements

1. **Basic arithmetic**: `evaluate("1 + 2")` → `3.0`; `evaluate("10 - 3")` → `7.0`; `evaluate("3 * 4")` → `12.0`; `evaluate("8 / 2")` → `4.0`
2. **Operator precedence**: `evaluate("2 + 3 * 4")` → `14.0` (multiplication before addition)
3. **Left-associativity**: `evaluate("10 - 3 - 2")` → `5.0` (not `9.0`); `evaluate("16 / 4 / 2")` → `2.0` (not `8.0`)
4. **Parentheses override precedence**: `evaluate("(2 + 3) * 4")` → `20.0`
5. **Nested parentheses**: `evaluate("((2 + 3) * (1 + 1))")` → `10.0`
6. **Unary minus on a literal**: `evaluate("-5")` → `-5.0`; `evaluate("-5 + 3")` → `-2.0`
7. **Unary minus on a parenthesized expression**: `evaluate("-(3 + 2)")` → `-5.0`
8. **Unary minus combined with binary operators**: `evaluate("3 * -2")` → `-6.0`; `evaluate("10 - -3")` → `13.0`
9. **Decimal literals**: `evaluate("1.5 * 2")` → `3.0`; `evaluate(".5 + .5")` → `1.0`; `evaluate("2.")` → `2.0`
10. **Whitespace handling**: `evaluate("  3  +  4  ")` → `7.0`; mixed tabs and spaces are also ignored
11. **Single number**: `evaluate("42")` → `42.0`; `evaluate("  7  ")` → `7.0`
12. **Division producing a non-integer**: `evaluate("1 / 4")` → `0.25`
13. **Complex combined expression**: `evaluate("3 + 4 * 2 / ( 1 - 5 )")` → `1.0`  
    *(because 4 * 2 = 8, 1 - 5 = -4, 8 / -4 = -2, 3 + -2 = 1)*
14. **Invalid input — empty string**: `evaluate("")` raises `ValueError`
15. **Invalid input — unmatched parenthesis**: `evaluate("(1 + 2")` raises `ValueError`
16. **Invalid input — unknown/invalid character**: `evaluate("1 $ 2")` raises `ValueError`
17. **Division by zero**: `evaluate("1 / 0")` raises `ZeroDivisionError`
18. **Result is always a `float`**: even when the mathematical result is a whole number (e.g., `evaluate("2 + 2")` returns `4.0`, not `4`)

