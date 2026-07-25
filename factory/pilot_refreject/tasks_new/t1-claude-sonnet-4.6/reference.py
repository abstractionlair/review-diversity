"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser implementing standard arithmetic
precedence: + and - have lower precedence than * and /.
"""


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError(f"Invalid expression: empty input")
    parser = _Parser(tokens)
    result = parser.parse_expression()
    if parser.pos != len(parser.tokens):
        raise ValueError(
            f"Invalid expression: unexpected token at position {parser.pos}"
        )
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(expression: str) -> list:
    """Convert the expression string into a list of tokens.

    Tokens are either:
    - float values (numbers)
    - single-character strings: '+', '-', '*', '/', '(', ')'
    """
    tokens = []
    i = 0
    s = expression
    n = len(s)

    while i < n:
        ch = s[i]

        # Skip whitespace
        if ch in (' ', '\t'):
            i += 1
            continue

        # Number: digits and optional decimal point
        if ch.isdigit() or ch == '.':
            j = i
            while j < n and (s[j].isdigit() or s[j] == '.'):
                j += 1
            num_str = s[i:j]
            # Validate it's a proper number (not just '.')
            try:
                value = float(num_str)
            except ValueError:
                raise ValueError(f"Invalid number literal: '{num_str}'")
            tokens.append(value)
            i = j
            continue

        # Operators and parentheses
        if ch in ('+', '-', '*', '/', '(', ')'):
            tokens.append(ch)
            i += 1
            continue

        # Unrecognized character
        raise ValueError(f"Unrecognized character: '{ch}'")

    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class _Parser:
    """
    Grammar (in order of increasing precedence):
        expression := term (('+' | '-') term)*
        term       := factor (('*' | '/') factor)*
        factor     := '-' factor | '(' expression ')' | NUMBER
    """

    def __init__(self, tokens: list):
        self.tokens = tokens
        self.pos = 0

    def _current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def _consume(self):
        tok = self._current()
        self.pos += 1
        return tok

    def parse_expression(self) -> float:
        """Parse an expression: term (('+' | '-') term)*"""
        left = self._parse_term()
        while self._current() in ('+', '-'):
            op = self._consume()
            right = self._parse_term()
            if op == '+':
                left += right
            else:
                left -= right
        return left

    def _parse_term(self) -> float:
        """Parse a term: factor (('*' | '/') factor)*"""
        left = self._parse_factor()
        while self._current() in ('*', '/'):
            op = self._consume()
            right = self._parse_factor()
            if op == '*':
                left *= right
            else:
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                left /= right
        return left

    def _parse_factor(self) -> float:
        """Parse a factor: '-' factor | '(' expression ')' | NUMBER"""
        tok = self._current()

        # Unary negation
        if tok == '-':
            self._consume()
            operand = self._parse_factor()
            return -operand

        # Parenthesized sub-expression
        if tok == '(':
            self._consume()  # consume '('
            value = self.parse_expression()
            closing = self._current()
            if closing != ')':
                raise ValueError("Mismatched parentheses: expected ')'")
            self._consume()  # consume ')'
            return value

        # Number literal
        if isinstance(tok, float):
            self._consume()
            return tok

        # Anything else is invalid
        if tok is None:
            raise ValueError("Unexpected end of expression")
        raise ValueError(f"Unexpected token: '{tok}'")
