# Task: Tokenize a Simple Mathematical Expression

## Overview

Implement a function `tokenize(expression)` that takes a string containing a mathematical expression and returns a list of tokens. Each token is a tuple `(type, value)` where `type` is a string describing the token kind and `value` is the parsed value.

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
| `"OP"` | One of `+`, `-`, `*`, `/`, `^` | `str` |
| `"LPAREN"` | Left parenthesis `(` | `str` (`"("`) |
| `"RPAREN"` | Right parenthesis `)` | `str` (`")"`) |

## Behavioral Requirements

1. **Whitespace is ignored**: Any spaces (or tabs) between tokens are silently skipped. Whitespace does not appear in the output.

2. **Integer literals** are sequences of one or more digits (`0`–`9`). They are returned as `("NUMBER", float(integer_string))`. For example, `"42"` → `("NUMBER", 42.0)`.

3. **Floating-point literals** contain exactly one decimal point, with digits on at least one side. Examples: `"3.14"`, `"0.5"`, `".5"`, `"5."`. All are returned as `("NUMBER", float(literal))`.

4. **Multi-digit and multi-character numbers** are consumed greedily — the longest possible number is matched. For example, `"123"` is a single `NUMBER` token `123.0`, not three separate tokens.

5. **Operators** `+`, `-`, `*`, `/`, `^` each produce a single `("OP", op_char)` token.

6. **Parentheses**: `(` produces `("LPAREN", "(")` and `)` produces `("RPAREN", ")")`.

7. **Empty string**: `tokenize("")` returns `[]`.

8. **Expression with only whitespace**: `tokenize("   ")` returns `[]`.

9. **Unary minus / leading minus**: A `-` character is always tokenized as an `("OP", "-")` token regardless of position. The tokenizer does NOT interpret it as part of a number literal.

10. **Invalid characters**: If the expression contains any character that is not a digit, `.`, `+`, `-`, `*`, `/`, `^`, `(`, `)`, or whitespace, the function must raise a `ValueError` with a message that includes the offending character. For example, `tokenize("1 + @")` should raise `ValueError`.

11. **Consecutive decimal points**: A token like `"1..2"` — where a number would contain more than one decimal point — is invalid. The function must raise a `ValueError` for such input.

12. **A lone decimal point** (`.` not adjacent to any digit) is invalid and must raise a `ValueError`.

13. **Negative numbers are not tokens**: There is no `"NUMBER"` token with a negative value. The negative sign is always a separate `("OP", "-")` token.

14. **The order of tokens** in the output list must match the left-to-right order they appear in the expression.

## Examples

```python
tokenize("1 + 2")
# [("NUMBER", 1.0), ("OP", "+"), ("NUMBER", 2.0)]

tokenize("3.14 * (2 + x)")
# raises ValueError  (x is invalid)

tokenize("(1.5 + .5) * 3.")
# [("LPAREN", "("), ("NUMBER", 1.5), ("OP", "+"), ("NUMBER", 0.5), ("RPAREN", ")"), ("OP", "*"), ("NUMBER", 3.0)]

tokenize("-1")
# [("OP", "-"), ("NUMBER", 1.0)]

tokenize("10 ^ 2")
# [("NUMBER", 10.0), ("OP", "^"), ("NUMBER", 2.0)]
```
