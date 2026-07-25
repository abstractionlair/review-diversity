# Task: Tokenize a Simple Mathematical Expression

## Overview

Implement a function `tokenize(expression)` that takes a string containing a mathematical expression and returns a list of tokens. Each token is a 2-tuple `(type, value)` where `type` is a string and `value` is the parsed value of the token.

## Function Signature

```python
def tokenize(expression: str) -> list[tuple[str, object]]:
    ...
```

## Token Types

The tokenizer must recognize the following token types (in order of priority):

| Type       | Description                                         | Value type |
|------------|-----------------------------------------------------|------------|
| `"NUMBER"` | Integer or floating-point literal                   | `float`    |
| `"OP"`     | One of `+`, `-`, `*`, `/`, `^`                      | `str`      |
| `"LPAREN"` | Left parenthesis `(`                                | `str`      |
| `"RPAREN"` | Right parenthesis `)`                               | `str`      |
| `"IDENT"`  | Identifier: starts with a letter or `_`, followed by letters, digits, or `_` | `str` |

## Behavioral Requirements

1. **Whitespace**: All whitespace characters (spaces, tabs, newlines) between tokens are silently ignored. Whitespace does not appear as a token.

2. **Numbers**: A number token matches an optional sequence of digits, optionally followed by a decimal point and more digits. Specifically:
   - Integer literals like `42` → `("NUMBER", 42.0)`
   - Floating-point literals like `3.14` → `("NUMBER", 3.14)`
   - A leading decimal point like `.5` → `("NUMBER", 0.5)`
   - A trailing decimal point like `5.` → `("NUMBER", 5.0)`
   - The value of a `NUMBER` token is always a Python `float`.

3. **Operators**: Each operator character `+`, `-`, `*`, `/`, `^` produces `("OP", "<char>")`.

4. **Parentheses**: `(` produces `("LPAREN", "(")` and `)` produces `("RPAREN", ")")`.

5. **Identifiers**: A sequence starting with a letter (`a-z`, `A-Z`) or underscore `_`, followed by zero or more letters, digits, or underscores. Value is the matched string as-is.

6. **Unknown characters**: If the tokenizer encounters a character that does not match any token type (and is not whitespace), it must raise a `ValueError` with a message containing the unrecognized character. Examples of invalid characters: `@`, `#`, `$`, `!`.

7. **Empty string**: Tokenizing an empty string `""` returns an empty list `[]`.

8. **Whitespace-only string**: Tokenizing a string containing only whitespace returns an empty list `[]`.

9. **Mixed expression**: A typical expression like `"3.14 * (x_1 + .5) / 2."` must produce tokens in left-to-right order matching the input.

10. **Adjacent tokens without spaces**: Tokens that are unambiguous without whitespace (e.g., `"2+3"`, `"(x)"`) must be tokenized correctly.

11. **Identifiers vs numbers**: A token starting with a digit is always a number; a token starting with a letter or underscore is always an identifier — they are never mixed.

12. **Multicharacter identifiers**: Identifiers can be multiple characters long, e.g., `"sin"`, `"my_var2"`.

## Return Type

A `list` of `(str, object)` tuples. The list is ordered left-to-right as tokens appear in the input.

## Error Behavior

- Raise `ValueError` for any unrecognized character.
- The error message must contain the offending character (so callers can identify which character caused the error).
