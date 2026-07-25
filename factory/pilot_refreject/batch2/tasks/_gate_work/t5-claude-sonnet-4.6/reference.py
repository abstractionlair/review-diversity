def tokenize(expression: str) -> list[tuple[str, object]]:
    """
    Tokenize a mathematical expression string into a list of (type, value) tuples.
    """
    tokens = []
    i = 0
    n = len(expression)

    while i < n:
        ch = expression[i]

        # Skip whitespace
        if ch in (' ', '\t'):
            i += 1
            continue

        # Number: starts with a digit or a '.'
        if ch.isdigit() or ch == '.':
            j = i
            dot_count = 0
            while j < n and (expression[j].isdigit() or expression[j] == '.'):
                if expression[j] == '.':
                    dot_count += 1
                    if dot_count > 1:
                        raise ValueError(
                            f"Invalid number token: too many decimal points in "
                            f"'{expression[i:j+1]}'"
                        )
                j += 1
            number_str = expression[i:j]
            tokens.append(("NUMBER", float(number_str)))
            i = j
            continue

        # Operators
        if ch in ('+', '-', '*', '/', '^'):
            tokens.append(("OP", ch))
            i += 1
            continue

        # Parentheses
        if ch == '(':
            tokens.append(("LPAREN", "("))
            i += 1
            continue

        if ch == ')':
            tokens.append(("RPAREN", ")"))
            i += 1
            continue

        # Anything else is invalid
        raise ValueError(f"Invalid character '{ch}' in expression")

    return tokens
