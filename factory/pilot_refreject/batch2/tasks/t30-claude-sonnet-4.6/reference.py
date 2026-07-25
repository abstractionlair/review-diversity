def tokenize(expression: str) -> list[tuple[str, object]]:
    """
    Tokenize a simple arithmetic expression into a list of (type, value) tuples.
    """
    tokens = []
    i = 0
    n = len(expression)

    while i < n:
        ch = expression[i]

        # Skip whitespace
        if ch in (' ', '\t', '\n', '\r'):
            i += 1
            continue

        # Number: must start with a digit
        if ch.isdigit():
            j = i
            while j < n and expression[j].isdigit():
                j += 1
            if j < n and expression[j] == '.':
                # There must be at least one digit after the decimal point
                if j + 1 >= n or not expression[j + 1].isdigit():
                    raise ValueError(
                        f"Invalid number: trailing decimal point at position {j}"
                    )
                j += 1  # consume the '.'
                while j < n and expression[j].isdigit():
                    j += 1
            tokens.append(("NUMBER", float(expression[i:j])))
            i = j
            continue

        # Leading decimal point — not a valid number start
        if ch == '.':
            raise ValueError(
                f"Invalid character '.' at position {i}: leading decimal point is not allowed"
            )

        # Operator
        if ch in ('+', '-', '*', '/', '^'):
            tokens.append(("OP", ch))
            i += 1
            continue

        # Left parenthesis
        if ch == '(':
            tokens.append(("LPAREN", "("))
            i += 1
            continue

        # Right parenthesis
        if ch == ')':
            tokens.append(("RPAREN", ")"))
            i += 1
            continue

        # Identifier: starts with letter or underscore
        if ch.isalpha() or ch == '_':
            j = i
            while j < n and (expression[j].isalnum() or expression[j] == '_'):
                j += 1
            tokens.append(("IDENT", expression[i:j]))
            i = j
            continue

        # Unknown character
        raise ValueError(
            f"Unknown character {ch!r} at position {i}"
        )

    return tokens
