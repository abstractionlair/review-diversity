"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser with the following grammar:

    expr   := term  (('+' | '-') term)*
    term   := unary (('*' | '/') unary)*
    unary  := '-' unary | primary
    primary := NUMBER | '(' expr ')'
"""


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")
    parser = _Parser(tokens)
    result = parser.parse_expr()
    if parser.pos != len(parser.tokens):
        raise ValueError(
            f"Unexpected token '{parser.tokens[parser.pos]}' at position {parser.pos}"
        )
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(text: str):
    """Return a list of token strings (numbers and single-char operators/parens)."""
    tokens = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in (' ', '\t'):
            i += 1
            continue
        if ch in '+-*/()':
            tokens.append(ch)
            i += 1
            continue
        # Try to read a number: optional digits, optional dot, optional digits
        if ch.isdigit() or ch == '.':
            j = i
            while j < len(text) and text[j].isdigit():
                j += 1
            if j < len(text) and text[j] == '.':
                j += 1
                while j < len(text) and text[j].isdigit():
                    j += 1
            num_str = text[i:j]
            if num_str == '.':
                raise ValueError(f"Invalid number literal '.' at position {i}")
            tokens.append(num_str)
            i = j
            continue
        raise ValueError(f"Unexpected character '{ch}' at position {i}")
    return tokens


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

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
        if tok is None:
            raise ValueError("Unexpected end of expression")
        if expected is not None and tok != expected:
            raise ValueError(f"Expected '{expected}', got '{tok}'")
        self.pos += 1
        return tok

    # expr := term (('+' | '-') term)*
    def parse_expr(self):
        left = self.parse_term()
        while self.current() in ('+', '-'):
            op = self.consume()
            right = self.parse_term()
            if op == '+':
                left += right
            else:
                left -= right
        return left

    # term := unary (('*' | '/') unary)*
    def parse_term(self):
        left = self.parse_unary()
        while self.current() in ('*', '/'):
            op = self.consume()
            right = self.parse_unary()
            if op == '*':
                left *= right
            else:
                if right == 0:
                    raise ValueError("Division by zero")
                left /= right
        return left

    # unary := '-' unary | primary
    def parse_unary(self):
        if self.current() == '-':
            self.consume('-')
            operand = self.parse_unary()
            return -operand
        return self.parse_primary()

    # primary := NUMBER | '(' expr ')'
    def parse_primary(self):
        tok = self.current()
        if tok is None:
            raise ValueError("Unexpected end of expression: expected a number or '('")
        if tok == '(':
            self.consume('(')
            val = self.parse_expr()
            self.consume(')')
            return val
        if tok == ')':
            raise ValueError(f"Unexpected ')' at position {self.pos}")
        # Check it looks like a number
        if tok in ('+', '-', '*', '/'):
            raise ValueError(
                f"Unexpected operator '{tok}' at position {self.pos}: expected a number or '('"
            )
        try:
            return float(tok)
        except ValueError:
            raise ValueError(f"Invalid token '{tok}' at position {self.pos}")
