"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser:
  expr   -> term (('+' | '-') term)*
  term   -> factor (('*' | '/') factor)*
  factor -> '+' factor | '-' factor | '(' expr ')' | NUMBER
"""


def evaluate(expression: str) -> float:
    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")
    parser = _Parser(tokens)
    result = parser.parse_expr()
    if parser.pos != len(parser.tokens):
        raise ValueError(
            f"Unexpected token at position {parser.pos}: {parser.tokens[parser.pos]}"
        )
    return float(result)


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def _tokenize(text: str):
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
        # Number: optional leading digits, optional dot, optional trailing digits
        if ch.isdigit() or ch == '.':
            j = i
            while j < len(text) and text[j].isdigit():
                j += 1
            if j < len(text) and text[j] == '.':
                j += 1
                while j < len(text) and text[j].isdigit():
                    j += 1
            num_str = text[i:j]
            # Must have at least one digit somewhere
            if num_str == '.':
                raise ValueError(f"Invalid number token: '{num_str}'")
            tokens.append(float(num_str))
            i = j
            continue
        raise ValueError(f"Unexpected character: '{ch}'")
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
        if expected is not None and tok != expected:
            raise ValueError(f"Expected '{expected}', got '{tok}'")
        self.pos += 1
        return tok

    def parse_expr(self):
        """expr -> term (('+' | '-') term)*"""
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
        """term -> factor (('*' | '/') factor)*"""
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
        """factor -> '-' factor | '+' factor | '(' expr ')' | NUMBER"""
        tok = self.peek()
        if tok == '-':
            self.consume()
            operand = self.parse_factor()
            return -operand
        if tok == '+':
            self.consume()
            operand = self.parse_factor()
            return +operand
        if tok == '(':
            self.consume('(')
            value = self.parse_expr()
            if self.peek() != ')':
                raise ValueError("Unmatched parenthesis: missing ')'")
            self.consume(')')
            return value
        if isinstance(tok, float):
            self.consume()
            return tok
        if tok is None:
            raise ValueError("Unexpected end of expression")
        raise ValueError(f"Unexpected token: '{tok}'")
