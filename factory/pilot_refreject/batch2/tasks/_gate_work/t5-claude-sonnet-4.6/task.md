# Task: Tokenize a Simple Mathematical Expression

## Overview

Implement a function `tokenize(expression)` that takes a string containing a mathematical expression and returns a list of tokens. Each token is a 2-tuple `(type, value)` where `type` is a string and `value` is the parsed value.

## Function Signature

```python
def tokenize(expression: str) -> list[tuple[str, object]]:
    ...
```

## Token Types

The tokenizer must recognize the following token types:

| Type | Description | Value type |
|------|-------------|------------|
| `"NUMBER"` | An integer or floating-point literal | `float` |
| `"OP"` | One of `+`, `-`, `*`, `/`, `^` | `str` (the operator character) |
| `"LPAREN"` | `(` | `str` `"("` |
| `"RPAREN"` | `)` | `str` `")"` |

## Behavioral Requirements

1. **Whitespace**: All whitespace (spaces, tabs) between tokens must be ignored. Whitespace within a number literal does not occur (numbers are contiguous sequences of digits and at most one decimal point).

2. **Integer literals**: A sequence of one or more digits with no decimal point must be returned as a `NUMBER` token with a `float` value (e.g., `"42"` → `("NUMBER", 42.0)`).

3. **Floating-point literals**: A sequence of digits containing exactly one `.` must be returned as a `NUMBER` token with a `float` value (e.g., `"3.14"` → `("NUMBER", 3.14)`).

4. **Operators**: Each of `+`, `-`, `*`, `/`, `^` is a single-character `OP` token with the character itself as the value.

5. **Parentheses**: `(` produces `("LPAREN", "(")` and `)` produces `("RPAREN", ")")`.

6. **Empty string**: `tokenize("")` must return an empty list `[]`.

7. **Whitespace-only string**: `tokenize("   ")` must return an empty list `[]`.

8. **Multi-digit and multi-decimal numbers**: Numbers may have multiple digits (e.g., `"123"`, `"0.001"`). A number like `"1.2.3"` is invalid (see error behavior).

9. **Unary minus context**: The tokenizer does NOT interpret unary minus — a `-` is always an `OP` token regardless of position.

10. **Invalid characters**: If the expression contains any character that is not a digit, `.`, `+`, `-`, `*`, `/`, `^`, `(`, `)`, or whitespace, the function must raise a `ValueError` with a message that includes the offending character.

11. **Invalid number format**: If a token that starts as a number (digit or `.`) contains more than one `.`, the function must raise a `ValueError`.

12. **Leading decimal**: A number may start with `.` (e.g., `".5"` → `("NUMBER", 0.5)`).

13. **Trailing decimal**: A number may end with `.` (e.g., `"5."` → `("NUMBER", 5.0)`).

14. **Adjacent tokens without spaces**: Expressions like `"3+4"` or `"(1.5*2)"` must be tokenized correctly without requiring spaces between tokens.

15. **Order preservation**: Tokens must appear in the list in the same left-to-right order as they appear in the expression.

## Error Behavior

- Raise `ValueError` for any unrecognized character.
- Raise `ValueError` for a number token containing more than one decimal point (e.g., `"1.2.3"`).

## Examples

```python
tokenize("1 + 2")
# → [("NUMBER", 1.0), ("OP", "+"), ("NUMBER", 2.0)]

tokenize("(3.14 * r) ^ 2")
# → [("LPAREN", "("), ("NUMBER", 3.14), ("OP", "*"), ("NUMBER", 1.0)... ]
# Actually:
# → [("LPAREN", "("), ("NUMBER", 3.14), ("OP", "*"), ... ]
# Note: 'r' would raise ValueError

tokenize("3+4*2")
# → [("NUMBER", 3.0), ("OP", "+"), ("NUMBER", 4.0), ("OP", "*"), ("NUMBER", 2.0)]

tokenize(".5 + 1.")
# → [("NUMBER", 0.5), ("OP", "+"), ("NUMBER", 1.0)]

tokenize("")
# → []
```
