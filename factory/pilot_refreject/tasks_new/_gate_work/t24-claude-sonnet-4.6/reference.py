"""
Reference implementation for evaluate(expression: str) -> float.

Uses a recursive-descent parser:
  expr   = term   (('+' | '-') term)*
  term   = factor (('*' | '/') factor)*
  factor = NUMBER | '(' expr ')' | '-' factor
"""

import re


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    if not isinstance(expression, str):
        raise TypeError("expression must be a str")

    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")

    pos, result = _parse_expr(tokens, 0)

    if pos != len(tokens):
        raise ValueError(f"Unexpected token at position {pos}: {tokens[pos]}")

    return float(result)


# ── Tokeniser ─────────────────────────────────────────────────────────────────

_TOKEN_RE = re.compile(r'\d+\.?\d*|[+\-*/()]')
_VALID_CHARS = re.compile(r'^[\d\s.+\-*/()]*$')


def _tokenize(expression: str) -> list:
    if not _VALID_CHARS.match(expression):
        raise ValueError(f"Invalid characters in expression: {expression!r}")

    tokens = _TOKEN_RE.findall(expression)
    return tokens


# ── Recursive-descent parser ──────────────────────────────────────────────────

def _parse_expr(tokens: list, pos: int):
    """expr = term (('+' | '-') term)*"""
    pos, left = _parse_term(tokens, pos)

    while pos < len(tokens) and tokens[pos] in ('+', '-'):
        op = tokens[pos]
        pos += 1
        pos, right = _parse_term(tokens, pos)
        if op == '+':
            left += right
        else:
            left -= right

    return pos, left


def _parse_term(tokens: list, pos: int):
    """term = factor (('*' | '/') factor)*"""
    pos, left = _parse_factor(tokens, pos)

    while pos < len(tokens) and tokens[pos] in ('*', '/'):
        op = tokens[pos]
        pos += 1
        pos, right = _parse_factor(tokens, pos)
        if op == '*':
            left *= right
        else:
            if right == 0:
                raise ZeroDivisionError("division by zero")
            left /= right

    return pos, left


def _parse_factor(tokens: list, pos: int):
    """factor = NUMBER | '(' expr ')' | '-' factor"""
    if pos >= len(tokens):
        raise ValueError("Unexpected end of expression")

    token = tokens[pos]

    # Unary minus
    if token == '-':
        pos += 1
        pos, val = _parse_factor(tokens, pos)
        return pos, -val

    # Parenthesised sub-expression
    if token == '(':
        pos += 1  # consume '('
        pos, val = _parse_expr(tokens, pos)
        if pos >= len(tokens) or tokens[pos] != ')':
            raise ValueError("Mismatched parentheses: expected ')'")
        pos += 1  # consume ')'
        return pos, val

    # Closing paren without matching open
    if token == ')':
        raise ValueError("Mismatched parentheses: unexpected ')'")

    # Operators where a number was expected
    if token in ('+', '*', '/'):
        raise ValueError(f"Unexpected operator '{token}' where operand expected")

    # Number literal
    try:
        return pos + 1, float(token)
    except ValueError:
        raise ValueError(f"Unrecognised token: {token!r}")
