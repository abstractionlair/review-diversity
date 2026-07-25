def evaluate(expression: str) -> float:
    """
    Parse and evaluate a simple arithmetic expression.

    Supports +, -, *, /, parentheses, integers, floats, and unary negation.
    Raises ValueError for malformed expressions and ZeroDivisionError for division by zero.
    """
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")
    parser = _Parser(tokens)
    result = parser.parse_expression()
    if parser.pos != len(parser.tokens):
        raise ValueError(f"Unexpected token at position {parser.pos}")
    return float(result)


def _tokenize(expression: str):
    """Convert expression string into a list of tokens (numbers, operators, parens)."""
    tokens = []
    i = 0
    s = expression
    while i < len(s):
        if s[i] in (' ', '\t'):
            i += 1
            continue
        if s[i].isdigit() or s[i] == '.':
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == '.'):
                j += 1
            num_str = s[i:j]
            try:
                tokens.append(float(num_str))
            except ValueError:
                raise ValueError(f"Invalid number: {num_str!r}")
            i = j
        elif s[i] in '+-*/()':
            tokens.append(s[i])
            i += 1
        else:
            raise ValueError(f"Unknown character: {s[i]!r}")
    return tokens


class _Parser:
    """
    Recursive descent parser for arithmetic expressions.

    Grammar:
        expression := term (('+' | '-') term)*
        term       := factor (('*' | '/') factor)*
        factor     := NUMBER | '(' expression ')' | '-' factor
    """

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected=None):
        tok = self.current()
        if expected is not None and tok != expected:
            raise ValueError(f"Expected {expected!r}, got {tok!r}")
        self.pos += 1
        return tok

    def parse_expression(self):
        """Parse addition and subtraction (lowest precedence)."""
        left = self.parse_term()
        while self.current() in ('+', '-'):
            op = self.consume()
            right = self.parse_term()
            if op == '+':
                left = left + right
            else:
                left = left - right
        return left

    def parse_term(self):
        """Parse multiplication and division (higher precedence)."""
        left = self.parse_factor()
        while self.current() in ('*', '/'):
            op = self.consume()
            right = self.parse_factor()
            if op == '*':
                left = left * right
            else:
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                left = left / right
        return left

    def parse_factor(self):
        """Parse a number, parenthesized expression, or unary negation."""
        tok = self.current()
        if tok is None:
            raise ValueError("Unexpected end of expression")
        if tok == '-':
            self.consume()
            operand = self.parse_factor()
            return -operand
        if tok == '(':
            self.consume('(')
            value = self.parse_expression()
            if self.current() != ')':
                raise ValueError("Unmatched parenthesis: missing ')'")
            self.consume(')')
            return value
        if isinstance(tok, float):
            self.consume()
            return tok
        raise ValueError(f"Unexpected token: {tok!r}")
