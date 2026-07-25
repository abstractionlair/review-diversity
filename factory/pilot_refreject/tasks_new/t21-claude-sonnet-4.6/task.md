# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Operations

The expression may contain:
- Non-negative integer and decimal literals (e.g., `3`, `4.5`, `0.25`)
- The four binary operators: `+`, `-`, `*`, `/`
- Parentheses `(` and `)` for grouping
- Whitespace (spaces) anywhere between tokens — whitespace must be ignored

## Operator Precedence and Associativity

- `*` and `/` have **higher** precedence than `+` and `-`
- All operators are **left-associative**
- Parentheses override precedence in the usual way

## Return Type

- Always return a `float`, even when the mathematical result is a whole number (e.g., `evaluate("2 + 3")` returns `5.0`).

## Error Behavior

Raise `ValueError` for any of the following invalid inputs:
- Empty string or whitespace-only string
- Division by zero (e.g., `"4 / 0"`)
- Unmatched parentheses (e.g., `"(1 + 2"` or `"1 + 2)"`)
- Unknown/unsupported characters in the expression
- Expression that does not reduce to a single value (e.g., `"1 +"` or `"* 3"`)

## Behavioral Requirements

1. **Basic arithmetic**: `"3 + 4"` → `7.0`, `"10 - 3"` → `7.0`, `"3 * 4"` → `12.0`, `"8 / 4"` → `2.0`
2. **Operator precedence**: `"2 + 3 * 4"` → `14.0` (not `20.0`)
3. **Left-associativity**: `"10 - 3 - 2"` → `5.0` (not `9.0`); `"16 / 4 / 2"` → `2.0` (not `8.0`)
4. **Parentheses**: `"(2 + 3) * 4"` → `20.0`; `"2 * (3 + (4 - 1))"` → `12.0`
5. **Whitespace handling**: `"  3  +  4  "` → `7.0`; `"3+4"` → `7.0`
6. **Decimal literals**: `"1.5 + 2.5"` → `4.0`; `"0.1 * 10"` → `1.0` (within float tolerance)
7. **Nested parentheses**: `"((2 + 3))"` → `5.0`
8. **Division producing float**: `"7 / 2"` → `3.5`
9. **Empty / whitespace-only input**: raises `ValueError`
10. **Division by zero**: `"4 / 0"` raises `ValueError`
11. **Unmatched opening parenthesis**: `"(1 + 2"` raises `ValueError`
12. **Unmatched closing parenthesis**: `"1 + 2)"` raises `ValueError`
13. **Trailing operator / incomplete expression**: `"1 +"` raises `ValueError`
14. **Leading operator (no left operand)**: `"* 3"` raises `ValueError`
15. **Unknown characters**: `"1 $ 2"` raises `ValueError`
16. **Single number**: `"42"` → `42.0`; `"3.14"` → `3.14`
17. **Expression with only parenthesized number**: `"(7)"` → `7.0`

