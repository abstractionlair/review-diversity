# Task: Tokenize and Evaluate Simple Arithmetic Expressions

## Overview

Implement a function `evaluate(expression)` that parses and evaluates a string containing a simple arithmetic expression and returns the numeric result.

## Function Signature

```python
def evaluate(expression: str) -> float
```

## What the function must do

The function receives a string `expression` and returns the result of evaluating it as a floating-point number.

### Supported operations (in order of precedence, lowest to highest)

1. **Addition** (`+`) and **Subtraction** (`-`) — lowest precedence, left-associative
2. **Multiplication** (`*`) and **Division** (`/`) — higher precedence, left-associative
3. **Unary negation** (`-`) — highest precedence among operators, applies to a single operand
4. **Parentheses** (`(` and `)`) — override precedence as usual

### Operands

- Integer and floating-point literals (e.g., `3`, `3.14`, `0.5`, `.5` is NOT required — numbers always have at least one digit before the decimal point).
- Numbers may appear inside parentheses.

### Whitespace

- The expression may contain arbitrary spaces between tokens; they must be ignored.

## Behavioral Requirements

1. **Basic addition**: `"1 + 2"` → `3.0`
2. **Basic subtraction**: `"10 - 3"` → `7.0`
3. **Basic multiplication**: `"4 * 5"` → `20.0`
4. **Basic division**: `"8 / 4"` → `2.0`
5. **Operator precedence**: multiplication and division bind more tightly than addition and subtraction. `"2 + 3 * 4"` → `14.0`
6. **Left-associativity**: `"10 - 3 - 2"` → `5.0` (not `9.0`); `"12 / 4 / 3"` → `1.0` (not `9.0`)
7. **Parentheses override precedence**: `"(2 + 3) * 4"` → `20.0`
8. **Nested parentheses**: `"((2 + 3) * (1 + 1))"` → `10.0`
9. **Unary negation**: `-3 + 5` → `2.0`; `-(3 + 5)` → `-8.0`
10. **Unary negation combined**: `"3 * -2"` → `-6.0`
11. **Floating-point operands**: `"1.5 + 2.5"` → `4.0`; `"3.0 * 2.0"` → `6.0`
12. **Single number**: `"42"` → `42.0`; `"-7"` → `-7.0`
13. **Whitespace tolerance**: `"  3  +  4  "` → `7.0`
14. **Division resulting in float**: `"7 / 2"` → `3.5`
15. **Complex expression**: `"3 + 4 * 2 / ( 1 - 5 )"` → `1.0`
16. **Invalid expression**: if the expression is empty (after stripping whitespace) or contains invalid characters (anything other than digits, `.`, `+`, `-`, `*`, `/`, `(`, `)`, and spaces), raise a `ValueError`.
17. **Division by zero**: raise a `ZeroDivisionError` if a division by zero is attempted.

## Error Behavior

- Raise `ValueError` for empty expressions or expressions containing invalid characters.
- Raise `ZeroDivisionError` for division by zero.
- Other malformed expressions (mismatched parentheses, consecutive operators with no operand, etc.) may raise any exception — the behavior is unspecified for those cases.
