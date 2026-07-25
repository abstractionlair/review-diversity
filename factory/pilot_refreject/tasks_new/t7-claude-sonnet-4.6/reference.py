import re


def tokenize(expression: str) -> list[tuple[str, object]]:
    """
    Tokenize a simple mathematical expression string into a list of (type, value) tuples.

    Token types: NUMBER (float), OP (str), LPAREN (str), RPAREN (str), IDENT (str).
    Raises ValueError for unrecognized characters.
    """
    tokens = []
    pos = 0
    length = len(expression)

    # Regex patterns for each token type
    number_pattern = re.compile(r'\d+\.?\d*|\.\d+')
    ident_pattern = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
    op_chars = set('+-*/^')

    while pos < length:
        ch = expression[pos]

        # Skip whitespace
        if ch in ' \t\n\r':
            pos += 1
            continue

        # Try to match a number
        m = number_pattern.match(expression, pos)
        if m:
            tokens.append(("NUMBER", float(m.group())))
            pos = m.end()
            continue

        # Try to match an identifier
        m = ident_pattern.match(expression, pos)
        if m:
            tokens.append(("IDENT", m.group()))
            pos = m.end()
            continue

        # Operator
        if ch in op_chars:
            tokens.append(("OP", ch))
            pos += 1
            continue

        # Parentheses
        if ch == '(':
            tokens.append(("LPAREN", "("))
            pos += 1
            continue

        if ch == ')':
            tokens.append(("RPAREN", ")"))
            pos += 1
            continue

        # Unrecognized character
        raise ValueError(f"Unrecognized character: {ch!r}")

    return tokens
