"""
Reference implementation for evaluate(expression: str) -> float.

Uses a recursive-descent parser:
  expr   := term (('+' | '-') term)*
  term   := factor (('*' | '/') factor)*
  factor := NUMBER | '(' expr ')' | '-' factor
"""


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    if not expression or not expression.strip():
        raise ValueError("Empty expression")

    # Validate characters
    for ch in expression:
        if ch not in '0123456789.+-*/() \t':
            raise ValueError("Invalid character")

    tokens = _tokenize(expression)
    parser = _Parser(tokens)
    result = parser.parse_expr()
    if parser.pos != len(parser.tokens):
        raise ValueError("Malformed expression")
    return float(result)


# ---------------------------------------------------------------------------
# Tokeniser
# ---------------------------------------------------------------------------

def _tokenize(expression: str):
    """Return a list of tokens: numbers (float) or single-char operators/parens."""
    tokens = []
    i = 0
    n = len(expression)
    while i < n:
        ch = expression[i]
        if ch in ' \t':
            i += 1
        elif ch in '+-*/()':
            tokens.append(ch)
            i += 1
        elif ch.isdigit() or ch == '.':
            j = i
            while j < n and (expression[j].isdigit() or expression[j] == '.'):
                j += 1
            num_str = expression[i:j]
            # Validate it's a proper float token (not just '.')
            try:
                value = float(num_str)
            except ValueError:
                raise ValueError("Malformed expression")
            tokens.append(value)
            i = j
        else:
            raise ValueError("Invalid character")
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

    def consume(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse_expr(self):
        """expr := term (('+' | '-') term)*"""
        left = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.consume()
            right = self.parse_term()
            if op == '+':
                left = left + right
            else:
                left = left - right
        return left

    def parse_term(self):
        """term := factor (('*' | '/') factor)*"""
        left = self.parse_factor()
        while self.peek() in ('*', '/'):
            op = self.consume()
            right = self.parse_factor()
            if op == '*':
                left = left * right
            else:
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                left = left / right
        return left

    def parse_factor(self):
        """factor := NUMBER | '(' expr ')' | '-' factor"""
        tok = self.peek()

        if tok is None:
            raise ValueError("Malformed expression")

        # Unary negation
        if tok == '-':
            self.consume()
            operand = self.parse_factor()
            return -operand

        # Unary plus (treat as no-op, but '+' at start of factor is malformed
        # unless we decide to allow it — per spec '+' is only binary, so raise)
        if tok == '+':
            raise ValueError("Malformed expression")

        # Number literal
        if isinstance(tok, float):
            self.consume()
            return tok

        # Parenthesised expression
        if tok == '(':
            self.consume()  # consume '('
            value = self.parse_expr()
            close = self.peek()
            if close != ')':
                raise ValueError("Mismatched parentheses")
            self.consume()  # consume ')'
            return value

        if tok == ')':
            raise ValueError("Mismatched parentheses")

        # Unexpected operator like '*' at start
        raise ValueError("Malformed expression")


# ---------------------------------------------------------------------------
# Post-parse validation for unmatched closing parens
# ---------------------------------------------------------------------------
# The parser's recursive descent naturally handles unmatched ')' by raising
# "Mismatched parentheses" when a ')' is encountered where a factor is expected,
# or when the parser finishes but there are leftover ')' tokens which would
# be caught by the pos != len(tokens) check; however, we need to make sure
# the error message is correct in that case.

# Override the final check to produce the right message for trailing ')':
_orig_evaluate = evaluate

def evaluate(expression: str) -> float:  # noqa: F811
    """Parse and evaluate a simple arithmetic expression string."""
    if not expression or not expression.strip():
        raise ValueError("Empty expression")

    for ch in expression:
        if ch not in '0123456789.+-*/() \t':
            raise ValueError("Invalid character")

    tokens = _tokenize(expression)
    parser = _Parser(tokens)

    try:
        result = parser.parse_expr()
    except ValueError:
        raise
    except ZeroDivisionError:
        raise

    # Leftover tokens after a complete expression
    if parser.pos != len(parser.tokens):
        remaining = parser.tokens[parser.pos:]
        if ')' in remaining:
            raise ValueError("Mismatched parentheses")
        raise ValueError("Malformed expression")

    return float(result)
