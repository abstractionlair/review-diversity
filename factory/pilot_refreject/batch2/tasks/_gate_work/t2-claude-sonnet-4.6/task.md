# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Operations

The expression may contain:
- **Integer and decimal literals** (e.g., `3`, `42`, `3.14`, `.5`, `2.`)
- **Binary operators**: `+`, `-`, `*`, `/`
- **Unary negation**: `-` applied to a number or parenthesized sub-expression (e.g., `-3`, `-(2+1)`)
- **Parentheses** for grouping (may be nested arbitrarily deep)
- **Whitespace**: spaces and tabs may appear anywhere between tokens and must be ignored

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`
- All binary operators are **left-associative**
- Unary `-` has higher precedence than binary operators

## Behavioral Requirements

1. **Basic arithmetic**: `"1 + 2"` → `3.0`, `"10 - 3"` → `7.0`, `"3 * 4"` → `12.0`, `"8 / 4"` → `2.0`
2. **Operator precedence**: `"2 + 3 * 4"` → `14.0` (multiplication before addition)
3. **Left-associativity**: `"10 - 3 - 2"` → `5.0` (not `9.0`), `"8 / 4 / 2"` → `1.0` (not `4.0`)
4. **Parentheses override precedence**: `"(2 + 3) * 4"` → `20.0`
5. **Nested parentheses**: `"((2 + 3) * (1 + 1))"` → `10.0`
6. **Unary negation**: `"-3 + 5"` → `2.0`, `"-(2 + 3)"` → `-5.0`
7. **Unary negation chaining**: `"--3"` (double negation) is NOT required to be supported; only a single leading unary minus needs to work.
8. **Decimal numbers**: `"1.5 * 2"` → `3.0`, `".5 + .5"` → `1.0`, `"2. + 1"` → `3.0`
9. **Whitespace handling**: `"  3  +  4  "` → `7.0`, `"3+4"` → `7.0` (no spaces is valid)
10. **Division producing a float**: `"7 / 2"` → `3.5`
11. **Negative result**: `"3 - 10"` → `-7.0`
12. **Mixed precedence chain**: `"2 + 3 * 4 - 1"` → `13.0`
13. **Unary minus before parenthesis**: `"-(3 * 2) + 10"` → `4.0`
14. **Single number**: `"42"` → `42.0`, `"-7"` → `-7.0`
15. **Invalid input**: if the expression is an empty string (after stripping whitespace), raise a `ValueError`. If the expression contains invalid characters (anything other than digits, `.`, `+`, `-`, `*`, `/`, `(`, `)`, spaces, tabs), raise a `ValueError`.
16. **Division by zero**: raise a `ZeroDivisionError` if a division by zero occurs (e.g., `"1 / 0"`).
17. **Mismatched parentheses**: raise a `ValueError` if parentheses are unbalanced (e.g., `"(1 + 2"` or `"1 + 2)"`).

## Return Type

Always return a `float`. Even if the result is a whole number, the return type must be `float`.

## Error Behavior

| Condition | Exception |
|---|---|
| Empty or whitespace-only expression | `ValueError` |
| Invalid characters in expression | `ValueError` |
| Unbalanced parentheses | `ValueError` |
| Division by zero | `ZeroDivisionError` |
