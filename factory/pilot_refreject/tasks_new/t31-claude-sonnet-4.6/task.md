# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Syntax

The expression may contain:
- **Integer and decimal literals** (e.g., `3`, `42`, `3.14`, `.5`, `10.`)
- **The four binary operators**: `+`, `-`, `*`, `/`
- **Unary minus** (e.g., `-3`, `-(2+1)`)
- **Parentheses** for grouping (arbitrarily nested)
- **Whitespace** (spaces and tabs) anywhere between tokens — whitespace is ignored

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`
- All binary operators are **left-associative**
- Unary minus has higher precedence than binary operators

## Behavioral Requirements

1. **Basic arithmetic**: `evaluate("1 + 2")` → `3.0`; `evaluate("10 - 3")` → `7.0`; `evaluate("4 * 5")` → `20.0`; `evaluate("9 / 4")` → `2.25`
2. **Operator precedence**: `evaluate("2 + 3 * 4")` → `14.0` (multiplication before addition)
3. **Left associativity**: `evaluate("10 - 3 - 2")` → `5.0` (not `9.0`); `evaluate("8 / 4 / 2")` → `1.0` (not `4.0`)
4. **Parentheses override precedence**: `evaluate("(2 + 3) * 4")` → `20.0`
5. **Unary minus**: `evaluate("-3")` → `-3.0`; `evaluate("-3 + 5")` → `2.0`; `evaluate("-(2 + 3)")` → `-5.0`
6. **Unary minus chaining**: `evaluate("--3")` → `3.0` (double negation)
7. **Decimal literals**: `evaluate("1.5 * 2")` → `3.0`; `evaluate(".5 + .5")` → `1.0`; `evaluate("2. + 1")` → `3.0`
8. **Whitespace handling**: arbitrary spaces/tabs between tokens are ignored
9. **Nested parentheses**: `evaluate("((2 + 3)) * (1 + (4 - 2))")` → `15.0`
10. **Division resulting in a float**: `evaluate("1 / 2")` → `0.5`
11. **Empty or blank string**: `evaluate("")` and `evaluate("   ")` must raise `ValueError`
12. **Invalid characters**: any character not in the allowed set raises `ValueError`
13. **Malformed expressions**: unbalanced parentheses (e.g., `"(1 + 2"`, `"1 + 2)"`) raise `ValueError`; missing operands (e.g., `"1 +"`, `"* 2"`) raise `ValueError`
14. **Division by zero**: `evaluate("1 / 0")` raises `ZeroDivisionError`
15. **Unary minus on expression**: `evaluate("5 * -2")` → `-10.0` (unary minus after binary operator)

## Return Type

Always returns a `float`. Integer results such as `6` must be returned as `6.0`.

## Error Behavior

- Raise `ValueError` for empty/blank input, invalid characters, unbalanced parentheses, or malformed expressions (missing operands/operators).
- Raise `ZeroDivisionError` for division by zero.
