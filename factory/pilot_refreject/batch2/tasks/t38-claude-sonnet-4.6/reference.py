def tokenize(expression: str) -> list[tuple[str, str]]:
    """
    Tokenize a mathematical expression string into a list of (token_type, value) tuples.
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

        # NUMBER: must start with a digit
        if ch.isdigit():
            start = i
            while i < n and expression[i].isdigit():
                i += 1
            # Check for decimal point followed by digits
            if i < n and expression[i] == '.':
                # Consume the decimal point
                i += 1
                # Consume digits after decimal point (there may be none, e.g. "1.")
                while i < n and expression[i].isdigit():
                    i += 1
            tokens.append(("NUMBER", expression[start:i]))
            continue

        # Standalone decimal point (not preceded by digit) is invalid
        if ch == '.':
            raise ValueError(f"Unexpected character: {ch}")

        # Operators
        if ch == '+':
            tokens.append(("PLUS", "+"))
            i += 1
            continue
        if ch == '-':
            tokens.append(("MINUS", "-"))
            i += 1
            continue
        if ch == '*':
            tokens.append(("STAR", "*"))
            i += 1
            continue
        if ch == '/':
            tokens.append(("SLASH", "/"))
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

        # Any other character is invalid
        raise ValueError(f"Unexpected character: {ch}")

    return tokens
