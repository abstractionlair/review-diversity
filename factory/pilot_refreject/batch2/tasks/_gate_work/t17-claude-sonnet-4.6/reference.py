"""
Reference implementation of evaluate(expression: str) -> float.

Uses a hand-written recursive-descent parser:
  expr   := term  (('+' | '-') term)*
  term   := factor (('*' | '/') factor)*
  factor := NUMBER | '(' expr ')' | '-' factor
"""


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    s = expression.strip()
    if not s:
        raise ValueError("Expression must not be empty or whitespace-only.")

    tokens = _tokenize(s)
    parser = _Parser(tokens)
    result = parser.parse_expr()
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(s: str):
    """Return a list of token strings from the expression string."""
    tokens = []
    i = 0
    while i < len(s):
        if s[i].isspace():
            i += 1
        elif s[i].isdigit() or s[i] == '.':
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == '.'):
                j += 1
            tokens.append(s[i:j])
            i = j
        elif s[i] in '+-*/()':
            tokens.append(s[i])
            i += 1
        else:
            raise ValueError(f"Unknown character: {s[i]!r}")
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class _Parser:
    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0

    def _peek(self):
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _consume(self):
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def parse_expr(self):
        """expr := term (('+' | '-') term)*"""
        left = self._parse_term()
        while self._peek() in ('+', '-'):
            op = self._consume()
            right = self._parse_term()
            if op == '+':
                left = left + right
            else:
                left = left - right
        return left

    def _parse_term(self):
        """term := factor (('*' | '/') factor)*"""
        left = self._parse_factor()
        while self._peek() in ('*', '/'):
            op = self._consume()
            right = self._parse_factor()
            if op == '*':
                left = left * right
            else:
                if right == 0:
                    raise ZeroDivisionError("Division by zero.")
                left = left / right
        return left

    def _parse_factor(self):
        """factor := NUMBER | '(' expr ')' | '-' factor"""
        tok = self._peek()
        if tok == '-':
            self._consume()
            operand = self._parse_factor()
            return -operand
        elif tok == '(':
            self._consume()          # consume '('
            value = self.parse_expr()
            self._consume()          # consume ')'
            return value
        else:
            # Must be a number literal
            return float(self._consume())
