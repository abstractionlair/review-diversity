"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser that handles:
  - addition and subtraction (lowest precedence)
  - multiplication and division (higher precedence)
  - parentheses (highest precedence)
  - integer and decimal number literals
  - whitespace (ignored)
"""


def evaluate(expression: str) -> float:
    """
    Parse and evaluate a simple arithmetic expression string.

    Supports +, -, *, /, parentheses, integer and decimal literals,
    and arbitrary whitespace.

    Raises ValueError for invalid input (empty, division by zero,
    unmatched parentheses, unknown characters, malformed expressions).
    """
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("Empty or whitespace-only expression")

    parser = _Parser(tokens)
    result = parser.parse_expression()
    parser.expect_end()
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(expression: str):
    """
    Convert the expression string into a list of tokens.
    Tokens are either floats (numbers) or single-character strings for operators/parens.
    Raises ValueError for unknown characters.
    """
    tokens = []
    i = 0
    while i < len(expression):
        ch = expression[i]
        if ch.isspace():
            i += 1
            continue
        if ch.isdigit() or ch == '.':
            # Read a number (integer or decimal)
            j = i
            dot_count = 0
            while j < len(expression) and (expression[j].isdigit() or expression[j] == '.'):
                if expression[j] == '.':
                    dot_count += 1
                    if dot_count > 1:
                        raise ValueError(f"Invalid number literal at position {j}")
                j += 1
            token_str = expression[i:j]
            try:
                tokens.append(float(token_str))
            except ValueError:
                raise ValueError(f"Invalid number literal: {token_str!r}")
            i = j
        elif ch in '+-*/()':
            tokens.append(ch)
            i += 1
        else:
            raise ValueError(f"Unknown character {ch!r} at position {i}")
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class _Parser:
    """
    Recursive-descent parser for arithmetic expressions.

    Grammar:
        expression := term (('+' | '-') term)*
        term       := factor (('*' | '/') factor)*
        factor     := NUMBER | '(' expression ')'
    """

    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0

    def _current(self):
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _consume(self):
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    def parse_expression(self):
        """expression := term (('+' | '-') term)*"""
        left = self._parse_term()
        while self._current() in ('+', '-'):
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
        while self._current() in ('*', '/'):
            op = self._consume()
            right = self._parse_factor()
            if op == '*':
                left = left * right
            else:
                if right == 0.0:
                    raise ValueError("Division by zero")
                left = left / right
        return left

    def _parse_factor(self):
        """factor := NUMBER | '(' expression ')'"""
        token = self._current()
        if token is None:
            raise ValueError("Unexpected end of expression; expected a number or '('")
        if isinstance(token, float):
            self._consume()
            return token
        if token == '(':
            self._consume()  # consume '('
            value = self.parse_expression()
            if self._current() != ')':
                raise ValueError("Unmatched '(': expected ')'")
            self._consume()  # consume ')'
            return value
        # token is an operator or ')'
        raise ValueError(f"Unexpected token {token!r}; expected a number or '('")

    def expect_end(self):
        """Raise ValueError if there are unconsumed tokens."""
        if self._current() is not None:
            raise ValueError(
                f"Unexpected token {self._current()!r} after expression"
            )
