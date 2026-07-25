"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser:
  expr   = term (('+' | '-') term)*
  term   = factor (('*' | '/') factor)*
  factor = '-' factor | '(' expr ')' | NUMBER
"""


def evaluate(expression: str) -> float:
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError(f"Invalid expression: {expression!r}")
    pos, result = _parse_expr(tokens, 0)
    if pos != len(tokens):
        raise ValueError(f"Unexpected token at position {pos}: {tokens[pos]!r}")
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(expression: str):
    """Return a list of token strings (numbers, operators, parentheses)."""
    tokens = []
    i = 0
    s = expression
    n = len(s)
    while i < n:
        ch = s[i]
        if ch in (' ', '\t'):
            i += 1
        elif ch in '+-*/()':
            tokens.append(ch)
            i += 1
        elif ch.isdigit() or ch == '.':
            j = i
            while j < n and (s[j].isdigit() or s[j] == '.'):
                j += 1
            tokens.append(s[i:j])
            i = j
        else:
            raise ValueError(f"Unexpected character {ch!r} in expression {expression!r}")
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

def _parse_expr(tokens, pos):
    """Parse an expression: term (('+' | '-') term)*"""
    pos, left = _parse_term(tokens, pos)
    while pos < len(tokens) and tokens[pos] in ('+', '-'):
        op = tokens[pos]
        pos += 1
        pos, right = _parse_term(tokens, pos)
        if op == '+':
            left = left + right
        else:
            left = left - right
    return pos, left


def _parse_term(tokens, pos):
    """Parse a term: factor (('*' | '/') factor)*"""
    pos, left = _parse_factor(tokens, pos)
    while pos < len(tokens) and tokens[pos] in ('*', '/'):
        op = tokens[pos]
        pos += 1
        pos, right = _parse_factor(tokens, pos)
        if op == '*':
            left = left * right
        else:
            if right == 0:
                raise ZeroDivisionError("Division by zero in expression")
            left = left / right
    return pos, left


def _parse_factor(tokens, pos):
    """Parse a factor: '-' factor | '(' expr ')' | NUMBER"""
    if pos >= len(tokens):
        raise ValueError("Unexpected end of expression")

    tok = tokens[pos]

    # Unary minus
    if tok == '-':
        pos += 1
        pos, val = _parse_factor(tokens, pos)
        return pos, -val

    # Parenthesized expression
    if tok == '(':
        pos += 1  # consume '('
        pos, val = _parse_expr(tokens, pos)
        if pos >= len(tokens) or tokens[pos] != ')':
            raise ValueError("Missing closing parenthesis")
        pos += 1  # consume ')'
        return pos, val

    # Number literal
    try:
        val = float(tok)
    except ValueError:
        raise ValueError(f"Expected a number but got {tok!r}")
    return pos + 1, val
