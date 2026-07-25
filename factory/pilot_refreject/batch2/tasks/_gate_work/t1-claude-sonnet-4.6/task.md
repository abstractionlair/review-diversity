# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression. The expression may contain integers, floating-point numbers, the four basic operators (`+`, `-`, `*`, `/`), and parentheses for grouping. Whitespace between tokens is allowed and should be ignored.

## Function Signature

```python
def evaluate(expression: str) -> float:
    ...
```

## Grammar Supported

```
expression = term (('+' | '-') term)*
term       = factor (('*' | '/') factor)*
factor     = NUMBER | '(' expression ')' | unary_minus
unary_minus = '-' factor
```

- Numbers may be integers or decimals (e.g., `3`, `3.14`, `.5`, `10.`).
- Operator precedence: `*` and `/` bind more tightly than `+` and `-`.
- Left-to-right associativity for all operators.
- Unary minus is supported (e.g., `-3`, `-(2+1)`).
- Nested parentheses are supported.

## Return Type

Returns a `float`.

## Behavioral Requirements

1. **Basic addition and subtraction**: `"1 + 2"` → `3.0`, `"10 - 3 - 2"` → `5.0` (left-associative).
2. **Basic multiplication and division**: `"2 * 3"` → `6.0`, `"10 / 4"` → `2.5`.
3. **Operator precedence**: `"2 + 3 * 4"` → `14.0`, `"10 - 2 * 3"` → `4.0`.
4. **Parentheses override precedence**: `"(2 + 3) * 4"` → `20.0`.
5. **Nested parentheses**: `"((2 + 3) * (1 + 1))"` → `10.0`.
6. **Unary minus on a number**: `"-3 + 5"` → `2.0`.
7. **Unary minus on a parenthesized expression**: `"-(2 + 3)"` → `-5.0`.
8. **Floating-point numbers**: `"1.5 * 2"` → `3.0`, `".5 + .5"` → `1.0`.
9. **Whitespace handling**: Arbitrary spaces between tokens must be ignored; `"  1  +  2  "` → `3.0`.
10. **Single number**: `"42"` → `42.0`, `"-7"` → `-7.0`.
11. **Division producing a decimal result**: `"1 / 3"` → approximately `0.3333...`.
12. **Chained operations of the same precedence**: `"100 / 10 / 2"` → `5.0` (left-associative).
13. **Mixed operations**: `"3 + 4 * 2 / (1 - 5)"` → `1.0`.
14. **`ZeroDivisionError`**: Dividing by zero (e.g., `"1 / 0"`) must raise a `ZeroDivisionError`.
15. **`ValueError`**: An invalid/malformed expression (e.g., `""`, `"1 +"`, `"(1 + 2"`) must raise a `ValueError`.

## Error Behavior

- **`ZeroDivisionError`**: raised when a divisor evaluates to zero.
- **`ValueError`**: raised for any malformed or empty expression string.

## Notes

- You do NOT need to support exponentiation or bitwise operators.
- Numbers are always finite (no `inf` or `nan` in input).
- The expression string will contain only ASCII characters.
