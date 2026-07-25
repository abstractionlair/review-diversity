# Task: Tokenize a Simple Mathematical Expression

## Overview

Implement a function `tokenize(expression)` that takes a string containing a mathematical expression and returns a list of tokens. Each token is a tuple of `(token_type, value)`.

## Function Signature

```python
def tokenize(expression: str) -> list[tuple[str, str]]
```

## Token Types

The tokenizer must recognize the following token types (in this exact string form):

| Token Type   | Description                                   | Examples               |
|--------------|-----------------------------------------------|------------------------|
| `"NUMBER"`   | Integer or decimal number (may be negative if preceded by valid unary minus context) | `"42"`, `"3.14"`, `"0"`, `"10.0"` |
| `"PLUS"`     | Addition operator `+`                         | `"+"`                  |
| `"MINUS"`    | Subtraction operator `-`                      | `"-"`                  |
| `"STAR"`     | Multiplication operator `*`                   | `"*"`                  |
| `"SLASH"`    | Division operator `/`                         | `"/"`                  |
| `"LPAREN"`   | Left parenthesis `(`                          | `"("`                  |
| `"RPAREN"`   | Right parenthesis `)`                         | `")"`                  |

**Note:** The tokenizer does NOT handle unary minus — a `-` is always a `MINUS` token regardless of context.

## Behavioral Requirements

1. **Whitespace is ignored**: Spaces and tabs between tokens are skipped entirely. They do not appear in the output.
2. **Multi-digit integers**: Numbers like `42`, `100`, `0` are tokenized as a single `NUMBER` token.
3. **Decimal numbers**: Numbers like `3.14`, `0.5`, `10.0` are tokenized as a single `NUMBER` token. A decimal point is only part of a number if it appears between digits (i.e., there must be at least one digit before the decimal point; `".5"` is invalid).
4. **Operator tokens**: Each operator character (`+`, `-`, `*`, `/`) produces exactly one token of the corresponding type.
5. **Parenthesis tokens**: `(` produces `LPAREN` and `)` produces `RPAREN`.
6. **Empty string**: `tokenize("")` returns an empty list `[]`.
7. **Whitespace-only string**: `tokenize("   ")` returns an empty list `[]`.
8. **Invalid characters**: If any character in the expression is not a digit, decimal point (within a valid number), operator (`+`, `-`, `*`, `/`), parenthesis, space, or tab, raise a `ValueError` with a message containing the invalid character. For example: `ValueError: "Unexpected character: @"`.
9. **Invalid decimal point**: A standalone `.` (decimal point not preceded by a digit) raises a `ValueError`.
10. **Token values**: The `value` field of each token is the exact substring from the expression that forms that token. For NUMBER tokens, this includes all digits and the decimal point if present. For operator/parenthesis tokens, it is the single character.
11. **Expression with only parentheses**: e.g., `"()"` returns `[("LPAREN", "("), ("RPAREN", ")")]`.
12. **Multiple operators in sequence**: e.g., `"+-"` returns `[("PLUS", "+"), ("MINUS", "-")]`.
13. **Numbers adjacent to operators without spaces**: e.g., `"1+2"` tokenizes correctly as `[("NUMBER","1"), ("PLUS","+"), ("NUMBER","2")]`.

## Return Type

A `list` of `tuple[str, str]`. Each tuple is `(token_type, value)` as described above.

## Error Behavior

- Raise `ValueError` for any unrecognized character.
- Raise `ValueError` for a standalone `.` not preceded by digits.
- The error message must contain the offending character.
