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
- **Integer and decimal literals** (e.g., `3`, `3.14`, `.5`, `10.`)
- **The four binary operators**: `+`, `-`, `*`, `/`
- **Unary minus** (e.g., `-3`, `-(2+1)`)
- **Parentheses** for grouping (arbitrarily nested)
- **Whitespace** (spaces and tabs) anywhere between tokens — whitespace is ignored

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`
- All binary operators are **left-associative**
- Unary minus has higher precedence than binary operators (it binds tightly to its operand)

## Behavioral Requirements

1. **Basic arithmetic**: `"1 + 2"` → `3.0`, `"10 - 3"` → `7.0`, `"4 * 5"` → `20.0`, `"9 / 4"` → `2.25`
2. **Operator precedence**: `"2 + 3 * 4"` → `14.0` (multiplication before addition)
3. **Left-associativity**: `"10 - 3 - 2"` → `5.0` (not `9.0`); `"8 / 4 / 2"` → `1.0` (not `4.0`)
4. **Parentheses override precedence**: `"(2 + 3) * 4"` → `20.0`
5. **Unary minus on a literal**: `"-5 + 3"` → `-2.0`
6. **Unary minus on a parenthesized sub-expression**: `"-(3 + 2)"` → `-5.0`
7. **Chained unary minus**: `"--5"` → `5.0` (double negation)
8. **Decimal literals**: `"1.5 * 2"` → `3.0`; `".5 + .5"` → `1.0`; `"2. + 1"` → `3.0`
9. **Whitespace tolerance**: `"  3  +  4  "` → `7.0`; `"3+4"` → `7.0`
10. **Division producing a float**: `"1 / 2"` → `0.5`
11. **Nested parentheses**: `"((2 + 3))"` → `5.0`; `"(1 + (2 * (3 + 4)))"` → `15.0`
12. **Mixed precedence with parentheses**: `"2 * (3 + 4) - 1"` → `13.0`
13. **Single number**: `"42"` → `42.0`; `"-7"` → `-7.0`
14. **Invalid input**: if the expression is malformed (e.g., empty string `""`, unmatched parentheses `"(1+2"`, consecutive operators `"1 ++ 2"`, or a bare operator `"*3"`), raise a `ValueError`.

## Return Type

Always returns a `float`. Even if the result is a whole number, it is returned as a `float`.

## Error Handling

Raise `ValueError` with a descriptive message for any malformed input, including:
- Empty string or whitespace-only string
- Unmatched or mismatched parentheses
- Missing operands (e.g., `"1 +"`, `"* 3"`)
- Consecutive binary operators (e.g., `"1 ++ 2"` — note: `"--5"` is valid as double unary minus)
