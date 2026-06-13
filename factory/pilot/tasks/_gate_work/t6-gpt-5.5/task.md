# Task: Evaluate a small integer arithmetic expression

Implement the following function in Python:

```python
def evaluate_expression(expression: str) -> int:
    ...
```

The function must parse and evaluate an arithmetic expression and return its integer result.

## Supported language

Expressions may contain only:

- ASCII decimal integer literals: `0` through `9`, one or more digits
- Binary operators: `+`, `-`, `*`
- Unary operators: `+`, `-`
- Parentheses: `(` and `)`
- Whitespace

Operator precedence, from highest to lowest:

1. Parenthesized expressions
2. Unary `+` and unary `-`
3. Multiplication `*`
4. Addition `+` and subtraction `-`

Binary operators of the same precedence are evaluated left-to-right.

## Behavioral requirements

- Return type must be `int`.
- Multi-digit integer literals must be supported.
- Integer literals may have leading zeroes; for example, `0012` has value `12`.
- Whitespace may appear before or after any token, including between a unary sign and the value it applies to.
- Whitespace may not split one integer literal into another valid integer literal; for example, `2 3` is invalid, not `23`.
- Parentheses may override precedence.
- Parentheses may be nested.
- Unary `+` and unary `-` may appear:
  - at the beginning of an expression,
  - after a binary operator,
  - before a parenthesized expression,
  - repeatedly, such as `--4` or `---(1 + 2)`.
- An empty string or a string containing only whitespace is invalid.
- If `expression` is not a `str`, raise `TypeError`.
- For any syntactically invalid expression, raise `ValueError`.
- Syntactically invalid expressions include, but are not limited to:
  - unsupported characters such as letters or `/`,
  - missing operands, such as `1 +`, `* 2`, or `1 + * 2`,
  - empty parentheses, such as `()`,
  - mismatched parentheses,
  - extra tokens after a complete expression,
  - implicit multiplication or adjacent primary expressions, such as `2(3 + 4)`, `(1 + 2)(3 + 4)`, or `2 3`.
