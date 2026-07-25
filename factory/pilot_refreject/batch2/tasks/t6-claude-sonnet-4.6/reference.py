"""
Reference implementation of evaluate(expression: str) -> float.

Uses a standard recursive-descent parser:
  expr   -> term (('+' | '-') term)*
  term   -> factor (('*' | '/') factor)*
  factor -> NUMBER | '(' expr ')' | '-' factor
"""

import re


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")
    parser = _Parser(tokens)
    result = parser.parse_expr()
    if parser.pos != len(parser.tokens):
        raise ValueError(f"Unexpected token at position {parser.pos}")
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

_TOKEN_RE = re.compile(
    r'\s*(?:'
    r'(\d+\.\d*|\.\d+|\d+)'   # group 1: number (int or float)
    r'|([+\-*/()])'            # group 2: operator or paren
    r'|(\S)'                   # group 3: unrecognized character
    r')\s*'
)


def _tokenize(expression: str) -> list:
    """Return a list of (type, value) token tuples."""
    tokens = []
    pos = 0
    s = expression
    while pos < len(s):
        m = _TOKEN_RE.match(s, pos)
        if not m:
            break
        if m.group(3) is not None:
            raise ValueError(f"Unrecognized character: {m.group(3)!r}")
        if m.group(1) is not None:
            tokens.append(('NUMBER', float(m.group(1))))
        elif m.group(2) is not None:
            tokens.append(('OP', m.group(2)))
        pos = m.end()
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class _Parser:
    def __init__(self, tokens: list):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected_type=None, expected_value=None):
        tok = self.peek()
        if tok is None:
            raise ValueError("Unexpected end of expression")
        if expected_type and tok[0] != expected_type:
            raise ValueError(f"Expected {expected_type}, got {tok}")
        if expected_value and tok[1] != expected_value:
            raise ValueError(f"Expected {expected_value!r}, got {tok[1]!r}")
        self.pos += 1
        return tok

    def parse_expr(self) -> float:
        """expr -> term (('+' | '-') term)*"""
        left = self.parse_term()
        while True:
            tok = self.peek()
            if tok and tok[0] == 'OP' and tok[1] in ('+', '-'):
                self.consume()
                right = self.parse_term()
                if tok[1] == '+':
                    left += right
                else:
                    left -= right
            else:
                break
        return left

    def parse_term(self) -> float:
        """term -> factor (('*' | '/') factor)*"""
        left = self.parse_factor()
        while True:
            tok = self.peek()
            if tok and tok[0] == 'OP' and tok[1] in ('*', '/'):
                self.consume()
                right = self.parse_factor()
                if tok[1] == '*':
                    left *= right
                else:
                    if right == 0.0:
                        raise ZeroDivisionError("Division by zero")
                    left /= right
            else:
                break
        return left

    def parse_factor(self) -> float:
        """factor -> NUMBER | '(' expr ')' | '-' factor"""
        tok = self.peek()
        if tok is None:
            raise ValueError("Unexpected end of expression in factor")

        if tok[0] == 'NUMBER':
            self.consume()
            return tok[1]

        if tok[0] == 'OP' and tok[1] == '-':
            self.consume()
            operand = self.parse_factor()
            return -operand

        if tok[0] == 'OP' and tok[1] == '(':
            self.consume()  # consume '('
            value = self.parse_expr()
            close = self.peek()
            if close is None or close[1] != ')':
                raise ValueError("Missing closing parenthesis")
            self.consume()  # consume ')'
            return value

        raise ValueError(f"Unexpected token in factor: {tok}")
