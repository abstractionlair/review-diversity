"""
Reference implementation of evaluate(expression: str) -> float.

Uses a standard recursive-descent parser:
  expression := term (('+' | '-') term)*
  term       := factor (('*' | '/') factor)*
  factor     := NUMBER | '(' expression ')' | ('+' | '-') factor
"""


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    if not expression or not expression.strip():
        raise ValueError("Expression must not be empty or whitespace-only.")

    tokens = _tokenize(expression)
    parser = _Parser(tokens)
    result = parser.parse_expression()
    if parser.pos != len(parser.tokens):
        raise ValueError(
            f"Unexpected token at position {parser.pos}: "
            f"'{parser.tokens[parser.pos]}'"
        )
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(expression: str):
    """Convert an expression string into a list of token strings."""
    tokens = []
    i = 0
    while i < len(expression):
        ch = expression[i]
        if ch in (' ', '\t'):
            i += 1
        elif ch in ('+', '-', '*', '/', '(', ')'):
            tokens.append(ch)
            i += 1
        elif ch.isdigit() or ch == '.':
            j = i
            while j < len(expression) and (expression[j].isdigit() or expression[j] == '.'):
                j += 1
            tokens.append(expression[i:j])
            i = j
        else:
            raise ValueError(f"Unrecognized character: '{ch}'")
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # -- helpers --

    def _current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def _consume(self, expected=None):
        tok = self._current()
        if tok is None:
            raise ValueError("Unexpected end of expression.")
        if expected is not None and tok != expected:
            raise ValueError(f"Expected '{expected}', got '{tok}'.")
        self.pos += 1
        return tok

    # -- grammar rules --

    def parse_expression(self):
        """expression := term (('+' | '-') term)*"""
        left = self.parse_term()
        while self._current() in ('+', '-'):
            op = self._consume()
            right = self.parse_term()
            if op == '+':
                left += right
            else:
                left -= right
        return left

    def parse_term(self):
        """term := factor (('*' | '/') factor)*"""
        left = self.parse_factor()
        while self._current() in ('*', '/'):
            op = self._consume()
            right = self.parse_factor()
            if op == '*':
                left *= right
            else:
                if right == 0:
                    raise ValueError("Division by zero.")
                left /= right
        return left

    def parse_factor(self):
        """factor := NUMBER | '(' expression ')' | ('+' | '-') factor"""
        tok = self._current()

        if tok is None:
            raise ValueError("Unexpected end of expression; expected a value.")

        # Unary plus / minus
        if tok == '+':
            self._consume()
            return +self.parse_factor()
        if tok == '-':
            self._consume()
            return -self.parse_factor()

        # Parenthesized sub-expression
        if tok == '(':
            self._consume('(')
            value = self.parse_expression()
            self._consume(')')
            return value

        # Binary operators appearing where a value is expected
        if tok in ('*', '/'):
            raise ValueError(
                f"Operator '{tok}' found where a value was expected."
            )

        # Closing paren where a value is expected → unbalanced
        if tok == ')':
            raise ValueError("Unexpected ')' in expression.")

        # Numeric literal
        try:
            return float(tok)
        except ValueError:
            raise ValueError(f"Unexpected token: '{tok}'")
