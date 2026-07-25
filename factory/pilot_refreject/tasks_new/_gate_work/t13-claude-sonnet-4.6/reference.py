"""
Reference implementation of the evaluate() function.

Grammar (recursive descent):
    expression := term (('+' | '-') term)*
    term       := factor (('*' | '/') factor)*
    factor     := NUMBER | '(' expression ')' | ('+' | '-') factor
"""


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    if not expression or not expression.strip():
        raise ValueError("Expression must not be empty or whitespace-only.")

    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("No tokens found in expression.")

    parser = _Parser(tokens)
    result = parser.parse_expression()
    parser.expect_end()
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(expression: str):
    """Return a list of tokens: numbers (float) or operator/paren characters."""
    tokens = []
    i = 0
    n = len(expression)
    while i < n:
        ch = expression[i]
        if ch in (' ', '\t'):
            i += 1
        elif ch in '+-*/()':
            tokens.append(ch)
            i += 1
        elif ch.isdigit() or ch == '.':
            j = i
            while j < n and (expression[j].isdigit() or expression[j] == '.'):
                j += 1
            tokens.append(float(expression[i:j]))
            i = j
        else:
            raise ValueError(f"Unrecognized character: {ch!r}")
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class _Parser:
    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0

    # -- helpers --

    def _peek(self):
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _consume(self):
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def expect_end(self):
        if self._pos != len(self._tokens):
            raise ValueError(
                f"Unexpected token {self._tokens[self._pos]!r} at position {self._pos}."
            )

    # -- grammar rules --

    def parse_expression(self) -> float:
        """expression := term (('+' | '-') term)*"""
        left = self._parse_term()
        while self._peek() in ('+', '-'):
            op = self._consume()
            right = self._parse_term()
            if op == '+':
                left += right
            else:
                left -= right
        return left

    def _parse_term(self) -> float:
        """term := factor (('*' | '/') factor)*"""
        left = self._parse_factor()
        while self._peek() in ('*', '/'):
            op = self._consume()
            right = self._parse_factor()
            if op == '*':
                left *= right
            else:
                if right == 0:
                    raise ValueError("Division by zero.")
                left /= right
        return left

    def _parse_factor(self) -> float:
        """factor := NUMBER | '(' expression ')' | ('+' | '-') factor"""
        tok = self._peek()

        if tok is None:
            raise ValueError("Unexpected end of expression; expected a value.")

        # Unary plus / minus
        if tok == '+':
            self._consume()
            return +self._parse_factor()
        if tok == '-':
            self._consume()
            return -self._parse_factor()

        # Parenthesized sub-expression
        if tok == '(':
            self._consume()  # consume '('
            value = self.parse_expression()
            closing = self._peek()
            if closing != ')':
                raise ValueError("Expected ')' but found end of expression or wrong token.")
            self._consume()  # consume ')'
            return value

        # Number literal
        if isinstance(tok, float):
            self._consume()
            return tok

        raise ValueError(f"Unexpected token {tok!r}; expected a number or '('.")
