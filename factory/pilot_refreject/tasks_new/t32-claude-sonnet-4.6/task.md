# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression involving integers and/or floating-point numbers, the four basic operators (`+`, `-`, `*`, `/`), and parentheses. The function must respect standard operator precedence (multiplication and division before addition and subtraction) and support left-to-right associativity for operators of the same precedence.

## Function Signature

```python
def evaluate(expression: str) -> float:
    ...
```

## Input

- `expression`: a non-empty string that may contain:
  - Integer and floating-point numeric literals (e.g., `3`, `2.5`, `.5`, `10.`)
  - Operators: `+`, `-`, `*`, `/`
  - Parentheses: `(`, `)`
  - Arbitrary whitespace (spaces and tabs) between tokens, which must be ignored

## Output

- Returns a `float` representing the evaluated result of the expression.

## Behavioral Requirements

1. **Basic arithmetic**: `"3 + 4"` → `7.0`, `"10 - 2.5"` → `7.5`, `"3 * 4"` → `12.0`, `"8 / 4"` → `2.0`.
2. **Operator precedence**: `*` and `/` bind tighter than `+` and `-`. For example, `"2 + 3 * 4"` → `14.0`, not `20.0`.
3. **Left-to-right associativity**: `"10 - 3 - 2"` → `5.0` (not `9.0`); `"12 / 4 / 3"` → `1.0` (not `9.0`).
4. **Parentheses override precedence**: `"(2 + 3) * 4"` → `20.0`; `"2 * (3 + 4)"` → `14.0`.
5. **Nested parentheses**: `"((2 + 3) * (1 + 1))"` → `10.0`.
6. **Unary negation**: A `-` at the start of the expression or immediately after an opening parenthesis is treated as unary negation. For example, `"-3 + 5"` → `2.0`; `"(-3 + 5)"` → `2.0`; `"-(3 + 2)"` → `-5.0`.
7. **Whitespace tolerance**: Spaces and tabs anywhere between tokens are ignored. `"  3  +  4  "` → `7.0`.
8. **Floating-point literals**: Literals like `.5`, `1.5`, `10.` are valid. `".5 + .5"` → `1.0`.
9. **Division by zero**: If the expression requires dividing by zero, raise a `ZeroDivisionError`.
10. **Invalid expression**: If the expression is malformed (e.g., unbalanced parentheses, unknown characters, missing operands like `"3 +"`, consecutive operators like `"3 ++ 4"`), raise a `ValueError`.
11. **Single number**: An expression consisting of just a single number (possibly with unary minus) is valid: `"42"` → `42.0`; `"-7"` → `-7.0`.
12. **Deeply chained operations**: `"1 + 2 + 3 + 4 + 5"` → `15.0`; `"2 * 3 * 4"` → `24.0`.

## Error Behavior

- **`ZeroDivisionError`**: Raised when a division by zero occurs during evaluation.
- **`ValueError`**: Raised for any syntactically or structurally invalid input (unbalanced parentheses, unexpected characters, empty sub-expressions, etc.).

## Notes

- The return type is always `float`, even for expressions that evaluate to whole numbers.
- You may assume the input string itself is a Python `str` object (not `None`).
- Do not use Python's `eval()` or any expression-parsing library.
