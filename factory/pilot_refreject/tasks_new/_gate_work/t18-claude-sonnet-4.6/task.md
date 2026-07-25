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

- `*` and `/` have higher precedence than `+` and `-`
- All operators are **left-associative**
- Parentheses override precedence in the standard way

## Return Type

Return a `float`. Even if the result is a whole number, return it as a `float` (e.g., `6.0`, not `6`).

## Error Behavior

- If `expression` is an empty string or contains only whitespace, raise `ValueError` with the message `"Empty expression"`.
- If `expression` contains any character that is not a digit, `.`, `+`, `-`, `*`, `/`, `(`, `)`, or space, raise `ValueError` with the message `"Invalid character: <char>"` where `<char>` is the offending character (the first one found, left to right).
- If the expression is syntactically malformed (e.g., mismatched parentheses, two consecutive operators, missing operand), raise `ValueError` with the message `"Malformed expression"`.
- Division by zero should raise `ZeroDivisionError`.

## Behavioral Requirements

1. Basic addition: `"1 + 2"` → `3.0`
2. Basic subtraction: `"10 - 3"` → `7.0`
3. Basic multiplication: `"3 * 4"` → `12.0`
4. Basic division: `"8 / 2"` → `4.0`
5. Operator precedence: `"2 + 3 * 4"` → `14.0` (multiplication before addition)
6. Left-associativity of subtraction: `"10 - 3 - 2"` → `5.0` (not `9.0`)
7. Left-associativity of division: `"24 / 4 / 2"` → `3.0` (not `12.0`)
8. Parentheses override precedence: `"(2 + 3) * 4"` → `20.0`
9. Nested parentheses: `"((2 + 3) * (1 + 1))"` → `10.0`
10. Decimal literals: `"1.5 + 2.5"` → `4.0`
11. Mixed precedence with parentheses: `"2 * (3 + 4) - 1"` → `13.0`
12. Expression with no spaces: `"3+4*2"` → `11.0`
13. Single number: `"42"` → `42.0`
14. Single decimal number: `"3.14"` → `3.14`
15. Empty string raises `ValueError("Empty expression")`
16. Whitespace-only string raises `ValueError("Empty expression")`
17. Invalid character (e.g., `"3 ^ 2"`) raises `ValueError("Invalid character: ^")`
18. Mismatched parentheses (e.g., `"(1 + 2"`) raises `ValueError("Malformed expression")`
19. Consecutive operators (e.g., `"1 ++ 2"`) raises `ValueError("Malformed expression")`
20. Division by zero (e.g., `"1 / 0"`) raises `ZeroDivisionError`
21. Complex expression: `"3.5 * 2 + (10 - 4) / 3"` → `9.0`
