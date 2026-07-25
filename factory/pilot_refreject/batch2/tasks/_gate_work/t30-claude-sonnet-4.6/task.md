# Task: Tokenize a Simple Arithmetic Expression

## Overview

Implement a function `tokenize(expression)` that takes a string representing an arithmetic expression and returns a list of tokens. Each token is a 2-tuple `(type, value)` where `type` is a string and `value` is the parsed value of the token.

## Function Signature

```python
def tokenize(expression: str) -> list[tuple[str, object]]:
    ...
```

## Token Types

The tokenizer must recognize the following token types (in order of priority):

| Type       | Description                                    | Value type |
|------------|------------------------------------------------|------------|
| `"NUMBER"` | An integer or floating-point literal           | `float`    |
| `"OP"`     | One of `+`, `-`, `*`, `/`, `^`                | `str`      |
| `"LPAREN"` | Left parenthesis `(`                          | `str`      |
| `"RPAREN"` | Right parenthesis `)`                         | `str`      |
| `"IDENT"`  | An identifier: starts with a letter or `_`, followed by letters, digits, or `_` | `str` |

## Behavioral Requirements

1. **Whitespace**: All whitespace characters (spaces, tabs, newlines) between tokens are ignored and do not produce tokens.

2. **Numbers**: A number may be an integer (`42`) or a floating-point literal with a decimal point (`3.14`). Numbers with a leading decimal point (`.5`) and numbers with a trailing decimal point (`5.`) are **not** valid number tokens — the decimal point in these cases should cause a `ValueError`. The value stored in the tuple must be a Python `float` (e.g., `42` → `42.0`).

3. **Operators**: Each operator character `+`, `-`, `*`, `/`, `^` is a single-character token with type `"OP"` and value equal to the operator character as a string.

4. **Parentheses**: `(` produces `("LPAREN", "(")` and `)` produces `("RPAREN", ")")`.

5. **Identifiers**: An identifier starts with an ASCII letter (`a`–`z`, `A`–`Z`) or underscore `_`, followed by zero or more ASCII letters, digits (`0`–`9`), or underscores. The value is the identifier string as-is.

6. **Empty input**: `tokenize("")` returns an empty list `[]`. Whitespace-only input also returns `[]`.

7. **Unknown characters**: If the expression contains any character that does not match any token type (and is not whitespace), raise a `ValueError` with a message that includes the offending character.

8. **Consecutive tokens**: Tokens may appear with or without whitespace between them. For example, `"x+y"` and `"x + y"` both produce three tokens.

9. **Multi-character numbers**: A sequence of digits (and at most one embedded decimal point between digits) is consumed as a single `NUMBER` token. For example, `"123"` → `[("NUMBER", 123.0)]` and `"1.5"` → `[("NUMBER", 1.5)]`.

10. **Multi-character identifiers**: A sequence of valid identifier characters starting with a letter or underscore is consumed as a single `IDENT` token. For example, `"foo_bar"` → `[("IDENT", "foo_bar")]`.

11. **Leading decimal point**: A `.` character that is not between two digit sequences (i.e., a standalone `.` or a `.` at the start of what looks like a number) must raise a `ValueError`.

12. **Trailing decimal point**: A number like `5.` where the decimal point is not followed by a digit must raise a `ValueError`.

## Examples

```python
tokenize("3 + 4.5")
# → [("NUMBER", 3.0), ("OP", "+"), ("NUMBER", 4.5)]

tokenize("foo_1 * (bar + 2)")
# → [("IDENT", "foo_1"), ("OP", "*"), ("LPAREN", "("), ("IDENT", "bar"), ("OP", "+"), ("NUMBER", 2.0), ("RPAREN", ")")]

tokenize("")
# → []

tokenize("x^2")
# → [("IDENT", "x"), ("OP", "^"), ("NUMBER", 2.0)]

tokenize("1.5 + .5")
# → raises ValueError

tokenize("3. + 1")
# → raises ValueError

tokenize("@")
# → raises ValueError
```
