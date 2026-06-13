def evaluate_expression(expression: str) -> int:
    if not isinstance(expression, str):
        raise TypeError("expression must be a str")

    text = expression
    length = len(text)
    pos = 0

    def skip_whitespace() -> None:
        nonlocal pos
        while pos < length and text[pos].isspace():
            pos += 1

    def parse_expression() -> int:
        nonlocal pos
        value = parse_term()

        while True:
            skip_whitespace()
            if pos < length and text[pos] in "+-":
                operator = text[pos]
                pos += 1
                rhs = parse_term()
                if operator == "+":
                    value += rhs
                else:
                    value -= rhs
            else:
                return value

    def parse_term() -> int:
        nonlocal pos
        value = parse_factor()

        while True:
            skip_whitespace()
            if pos < length and text[pos] == "*":
                pos += 1
                value *= parse_factor()
            else:
                return value

    def parse_factor() -> int:
        nonlocal pos
        skip_whitespace()

        sign = 1
        while pos < length and text[pos] in "+-":
            if text[pos] == "-":
                sign *= -1
            pos += 1
            skip_whitespace()

        return sign * parse_primary()

    def parse_primary() -> int:
        nonlocal pos
        skip_whitespace()

        if pos >= length:
            raise ValueError("expected integer or '('")

        char = text[pos]

        if "0" <= char <= "9":
            start = pos
            while pos < length and "0" <= text[pos] <= "9":
                pos += 1
            return int(text[start:pos])

        if char == "(":
            pos += 1
            value = parse_expression()
            skip_whitespace()
            if pos >= length or text[pos] != ")":
                raise ValueError("missing closing parenthesis")
            pos += 1
            return value

        raise ValueError("expected integer or '('")

    skip_whitespace()
    if pos >= length:
        raise ValueError("expression is empty")

    result = parse_expression()
    skip_whitespace()

    if pos != length:
        raise ValueError("unexpected token after complete expression")

    return result
