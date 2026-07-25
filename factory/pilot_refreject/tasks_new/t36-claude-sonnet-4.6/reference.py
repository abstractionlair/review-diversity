"""
Reference implementation of evaluate(expression).

Uses a standard recursive-descent parser:
  expr   -> term (('+' | '-') term)*
  term   -> factor (('*' | '/') factor)*
  factor -> NUMBER | '(' expr ')' | '-' factor
"""
import re


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Expression must be a non-empty string.")

    # Validate characters: only digits, '.', operators, parens, whitespace allowed
    if re.search(r'[^\d\.\+\-\*\/\(\)\s]', expression):
        raise ValueError(f"Invalid characters in expression: {expression!r}")

    tokens = _tokenize(expression)
    parser = _Parser(tokens)
    result = parser.parse_expr()
    if parser.pos != len(parser.tokens):
        raise ValueError("Unexpected tokens remaining after parsing.")
    return float(result)


def _tokenize(expression: str):
    """Convert the expression string into a list of tokens."""
    token_pattern = re.compile(
        r'\d+\.\d*|\d+|[+\-*/()]'
    )
    tokens = token_pattern.findall(expression)
    return tokens


class _Parser:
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

    def parse_expr(self):
        """expr -> term (('+' | '-') term)*"""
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
        """term -> factor (('*' | '/') factor)*"""
        left = self.parse_factor()
        while self.current() in ('*', '/'):
            op = self.consume()
            right = self.parse_factor()
            if op == '*':
                left = left * right
            else:
                if right == 0:
                    raise ZeroDivisionError("Division by zero in expression.")
                left = left / right
        return left

    def parse_factor(self):
        """factor -> NUMBER | '(' expr ')' | '-' factor"""
        tok = self.current()
        if tok is None:
            raise ValueError("Unexpected end of expression.")
        if tok == '-':
            self.consume()
            operand = self.parse_factor()
            return -operand
        if tok == '(':
            self.consume('(')
            val = self.parse_expr()
            self.consume(')')
            return val
        # Must be a number
        try:
            val = float(self.consume())
            return val
        except (ValueError, TypeError):
            raise ValueError(f"Unexpected token: {tok!r}")
