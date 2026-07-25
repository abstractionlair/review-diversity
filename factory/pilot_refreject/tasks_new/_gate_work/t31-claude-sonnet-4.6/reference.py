"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser:
  expression := term (('+' | '-') term)*
  term       := factor (('*' | '/') factor)*
  factor     := '+' factor | '-' factor | '(' expression ')' | number
  number     := [0-9]* ('.' [0-9]*)? | '.' [0-9]+
"""


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")
    parser = _Parser(tokens)
    result = parser.parse_expression()
    if parser.pos != len(parser.tokens):
        raise ValueError(
            f"Unexpected token at position {parser.pos}: {parser.tokens[parser.pos]!r}"
        )
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(expression: str) -> list:
    """Convert expression string into a list of tokens (numbers and operators)."""
    tokens = []
    i = 0
    allowed_chars = set("0123456789.+-*/()\t ")
    for ch in expression:
        if ch not in allowed_chars:
            raise ValueError(f"Invalid character: {ch!r}")

    while i < len(expression):
        ch = expression[i]
        if ch in (' ', '\t'):
            i += 1
            continue
        if ch in '+-*/()':
            tokens.append(ch)
            i += 1
        elif ch.isdigit() or ch == '.':
            j = i
            while j < len(expression) and (expression[j].isdigit() or expression[j] == '.'):
                j += 1
            num_str = expression[i:j]
            # Validate: not just a bare dot with nothing
            if num_str == '.':
                raise ValueError(f"Invalid number literal: {num_str!r}")
            tokens.append(float(num_str))
            i = j
        else:
            raise ValueError(f"Invalid character: {ch!r}")

    if not tokens:
        raise ValueError("Empty expression")
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class _Parser:
    def __init__(self, tokens: list):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected=None):
        tok = self.current()
        if tok is None:
            raise ValueError("Unexpected end of expression")
        if expected is not None and tok != expected:
            raise ValueError(f"Expected {expected!r} but got {tok!r}")
        self.pos += 1
        return tok

    def parse_expression(self) -> float:
        """expression := term (('+' | '-') term)*"""
        left = self.parse_term()
        while self.current() in ('+', '-'):
            op = self.consume()
            right = self.parse_term()
            if op == '+':
                left = left + right
            else:
                left = left - right
        return left

    def parse_term(self) -> float:
        """term := factor (('*' | '/') factor)*"""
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

    def parse_factor(self) -> float:
        """factor := '-' factor | '+' factor | '(' expression ')' | number"""
        tok = self.current()

        if tok == '-':
            self.consume()
            operand = self.parse_factor()
            return -operand

        if tok == '+':
            self.consume()
            operand = self.parse_factor()
            return operand

        if tok == '(':
            self.consume('(')
            value = self.parse_expression()
            self.consume(')')
            return value

        if isinstance(tok, float):
            self.consume()
            return tok

        if tok is None:
            raise ValueError("Unexpected end of expression: expected a number or '('")

        raise ValueError(f"Unexpected token: {tok!r}")
