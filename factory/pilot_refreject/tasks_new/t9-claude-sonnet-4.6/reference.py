"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser:
  expr   ::= term (('+' | '-') term)*
  term   ::= factor (('*' | '/') factor)*
  factor ::= '-' factor | '(' expr ')' | NUMBER
"""


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    if not expression or not expression.strip():
        raise ValueError("Expression must not be empty or whitespace-only.")

    tokens = _tokenize(expression)
    parser = _Parser(tokens)
    result = parser.parse_expr()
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
    """Return a flat list of token strings from the expression."""
    tokens = []
    i = 0
    valid_chars = set("0123456789.+-*/() ")
    for ch in expression:
        if ch not in valid_chars:
            raise ValueError(f"Invalid character in expression: '{ch}'")

    while i < len(expression):
        ch = expression[i]
        if ch == ' ':
            i += 1
            continue
        if ch.isdigit() or ch == '.':
            j = i
            while j < len(expression) and (expression[j].isdigit() or expression[j] == '.'):
                j += 1
            tokens.append(expression[i:j])
            i = j
        elif ch in '+-*/()':
            tokens.append(ch)
            i += 1
        else:
            raise ValueError(f"Invalid character in expression: '{ch}'")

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
            raise ValueError("Unexpected end of expression.")
        if expected is not None and tok != expected:
            raise ValueError(f"Expected '{expected}', got '{tok}'.")
        self.pos += 1
        return tok

    def parse_expr(self):
        """expr ::= term (('+' | '-') term)*"""
        value = self.parse_term()
        while self.peek() in ('+', '-'):
            op = self.consume()
            right = self.parse_term()
            if op == '+':
                value = value + right
            else:
                value = value - right
        return value

    def parse_term(self):
        """term ::= factor (('*' | '/') factor)*"""
        value = self.parse_factor()
        while self.peek() in ('*', '/'):
            op = self.consume()
            right = self.parse_factor()
            if op == '*':
                value = value * right
            else:
                if right == 0:
                    raise ValueError("Division by zero.")
                value = value / right
        return value

    def parse_factor(self):
        """factor ::= '-' factor | '(' expr ')' | NUMBER"""
        tok = self.peek()
        if tok is None:
            raise ValueError("Unexpected end of expression.")

        # Unary minus
        if tok == '-':
            self.consume('-')
            operand = self.parse_factor()
            return -operand

        # Parenthesised sub-expression
        if tok == '(':
            self.consume('(')
            value = self.parse_expr()
            closing = self.peek()
            if closing != ')':
                raise ValueError("Unmatched '(' — missing closing ')'.")
            self.consume(')')
            return value

        # Unmatched closing parenthesis
        if tok == ')':
            raise ValueError("Unmatched ')' — no matching '('.")

        # Number literal
        try:
            value = float(tok)
            self.consume()
            return value
        except ValueError:
            raise ValueError(f"Invalid token: '{tok}'.")
