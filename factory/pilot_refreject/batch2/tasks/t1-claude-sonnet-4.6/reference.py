"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser following the grammar:
    expression = term (('+' | '-') term)*
    term       = factor (('*' | '/') factor)*
    factor     = NUMBER | '(' expression ')' | '-' factor
"""


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError(f"Empty or invalid expression: {expression!r}")
    pos = [0]  # mutable container so nested functions can update it

    def peek():
        if pos[0] < len(tokens):
            return tokens[pos[0]]
        return None

    def consume(expected=None):
        tok = peek()
        if tok is None:
            raise ValueError("Unexpected end of expression")
        if expected is not None and tok != expected:
            raise ValueError(f"Expected {expected!r}, got {tok!r}")
        pos[0] += 1
        return tok

    def parse_expression():
        left = parse_term()
        while peek() in ('+', '-'):
            op = consume()
            right = parse_term()
            if op == '+':
                left += right
            else:
                left -= right
        return left

    def parse_term():
        left = parse_factor()
        while peek() in ('*', '/'):
            op = consume()
            right = parse_factor()
            if op == '*':
                left *= right
            else:
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                left /= right
        return left

    def parse_factor():
        tok = peek()
        if tok is None:
            raise ValueError("Unexpected end of expression in factor")
        if tok == '(':
            consume('(')
            val = parse_expression()
            consume(')')
            return val
        elif tok == '-':
            consume('-')
            val = parse_factor()
            return -val
        else:
            # Must be a number token
            try:
                val = float(consume())
            except (ValueError, TypeError):
                raise ValueError(f"Invalid token {tok!r} in expression")
            return val

    result = parse_expression()

    # Ensure all tokens were consumed
    if pos[0] != len(tokens):
        raise ValueError(
            f"Unexpected token {tokens[pos[0]]!r} at position {pos[0]}"
        )

    return float(result)


def _tokenize(expression: str):
    """
    Convert an expression string into a list of token strings.
    Tokens are: numbers (int or float), operators (+, -, *, /),
    and parentheses.
    Raises ValueError on unrecognised characters.
    """
    import re
    token_pattern = re.compile(
        r'\s*'                      # skip leading whitespace
        r'('
        r'\d+\.?\d*'               # integer or decimal like 3 or 3.14 or 3.
        r'|\.\d+'                  # decimal like .5
        r'|[+\-*/()]'              # operators and parens
        r')'
    )
    tokens = []
    pos = 0
    s = expression.strip()
    if not s:
        return tokens

    while pos < len(s):
        m = token_pattern.match(s, pos)
        if not m:
            raise ValueError(
                f"Invalid character {s[pos]!r} at position {pos}"
            )
        token = m.group(1)
        tokens.append(token)
        pos = m.end()
        # Skip any whitespace after the token
        while pos < len(s) and s[pos] == ' ':
            pos += 1

    return tokens
