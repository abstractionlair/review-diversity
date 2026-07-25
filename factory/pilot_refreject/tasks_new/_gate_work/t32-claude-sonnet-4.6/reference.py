"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser:
  expr   := term (('+' | '-') term)*
  term   := factor (('*' | '/') factor)*
  factor := NUMBER | '(' expr ')' | '-' factor
"""


def evaluate(expression: str) -> float:
    tokens = _tokenize(expression)
    parser = _Parser(tokens)
    result = parser.parse_expr()
    if parser.pos != len(parser.tokens):
        raise ValueError(
            f"Unexpected token at position {parser.pos}: {parser.tokens[parser.pos]!r}"
        )
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(expression: str):
    """Return a list of tokens: numbers (as str) or single-char operators/parens."""
    tokens = []
    i = 0
    n = len(expression)
    while i < n:
        ch = expression[i]
        if ch in (' ', '\t'):
            i += 1
            continue
        if ch in '+-*/()':
            tokens.append(ch)
            i += 1
        elif ch.isdigit() or ch == '.':
            # Collect a numeric literal
            j = i
            while j < n and (expression[j].isdigit() or expression[j] == '.'):
                j += 1
            num_str = expression[i:j]
            # Validate: at most one dot
            if num_str.count('.') > 1:
                raise ValueError(f"Invalid numeric literal: {num_str!r}")
            # Must have at least one digit
            if all(c == '.' for c in num_str):
                raise ValueError(f"Invalid numeric literal: {num_str!r}")
            tokens.append(num_str)
            i = j
        else:
            raise ValueError(f"Unexpected character: {ch!r}")
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected=None):
        tok = self.peek()
        if tok is None:
            raise ValueError("Unexpected end of expression")
        if expected is not None and tok != expected:
            raise ValueError(f"Expected {expected!r} but got {tok!r}")
        self.pos += 1
        return tok

    def parse_expr(self):
        """expr := term (('+' | '-') term)*"""
        left = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.consume()
            right = self.parse_term()
            if op == '+':
                left += right
            else:
                left -= right
        return left

    def parse_term(self):
        """term := factor (('*' | '/') factor)*"""
        left = self.parse_factor()
        while self.peek() in ('*', '/'):
            op = self.consume()
            right = self.parse_factor()
            if op == '*':
                left *= right
            else:
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                left /= right
        return left

    def parse_factor(self):
        """factor := NUMBER | '(' expr ')' | '-' factor"""
        tok = self.peek()
        if tok is None:
            raise ValueError("Unexpected end of expression: expected a value")

        if tok == '-':
            self.consume()
            operand = self.parse_factor()
            return -operand

        if tok == '(':
            self.consume('(')
            value = self.parse_expr()
            self.consume(')')
            return value

        # Must be a number
        try:
            float(tok)
        except (ValueError, TypeError):
            raise ValueError(f"Expected a number or '(' but got {tok!r}")
        self.consume()
        return float(tok)
