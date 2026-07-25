# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
    ...
```

## Supported Syntax

The expression may contain:
- **Integer and decimal literals** (e.g., `3`, `42`, `3.14`, `.5`, `2.`)
- **The four binary operators**: `+`, `-`, `*`, `/`
- **Unary negation**: a `-` sign immediately preceding a number or a parenthesized sub-expression (e.g., `-3`, `-(2+1)`)
- **Parentheses** for grouping (arbitrarily nested)
- **Whitespace** (spaces and tabs) anywhere between tokens — whitespace is ignored

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`
- All operators are **left-associative**
- Parentheses override precedence in the standard way

## Return Type

Always return a Python `float`.

## Error Handling

- If `expression` is an empty string (or contains only whitespace), raise `ValueError` with the message `"Empty expression"`.
- If the expression contains an **unmatched parenthesis** (either direction), raise `ValueError` with the message `"Mismatched parentheses"`.
- If the expression contains a **division by zero**, raise `ZeroDivisionError` with the message `"Division by zero"`.
- If the expression contains any **invalid character** (anything other than digits, `.`, `+`, `-`, `*`, `/`, `(`, `)`, space, tab), raise `ValueError` with the message `"Invalid character"`.
- If the expression is otherwise **malformed** (e.g., two operators in a row with no operand, or a dangling operator at the end), raise `ValueError` with the message `"Malformed expression"`.

## Behavioral Requirements

1. Basic arithmetic: `"1 + 2"` → `3.0`, `"10 - 3"` → `7.0`, `"3 * 4"` → `12.0`, `"7 / 2"` → `3.5`
2. Operator precedence: `"2 + 3 * 4"` → `14.0` (not `20.0`)
3. Left-associativity: `"10 - 3 - 2"` → `5.0` (not `9.0`)
4. Parentheses override precedence: `"(2 + 3) * 4"` → `20.0`
5. Nested parentheses: `"((2 + 3)) * (1 + 1)"` → `10.0`
6. Unary negation on a literal: `"-3 + 5"` → `2.0`
7. Unary negation on a parenthesized expression: `"-(2 + 3)"` → `-5.0`
8. Decimal literals: `"1.5 * 2"` → `3.0`, `".5 + .5"` → `1.0`, `"2. + 1"` → `3.0`
9. Whitespace is ignored: `"  3  +  4  "` → `7.0`
10. Empty or whitespace-only input raises `ValueError("Empty expression")`
11. Unmatched opening parenthesis raises `ValueError("Mismatched parentheses")`
12. Unmatched closing parenthesis raises `ValueError("Mismatched parentheses")`
13. Division by zero raises `ZeroDivisionError("Division by zero")`
14. Invalid characters raise `ValueError("Invalid character")`
15. Malformed expressions (e.g., `"1 +"`, `"* 2"`, `"1 + + 2"`) raise `ValueError("Malformed expression")`
16. A standalone number `"42"` → `42.0`
17. Chained division: `"8 / 2 / 2"` → `2.0` (left-associative)
18. Unary negation combined with multiplication: `"-3 * -2"` → `6.0`
