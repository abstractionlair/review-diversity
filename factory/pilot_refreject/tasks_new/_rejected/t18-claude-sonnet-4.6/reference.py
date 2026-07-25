"""
Reference implementation of evaluate(expression: str) -> float.

Uses a recursive-descent parser:
  expr   = term (('+' | '-') term)*
  term   = factor (('*' | '/') factor)*
  factor = NUMBER | '(' expr ')'
"""


def evaluate(expression: str) -> float:
    if not expression or not expression.strip():
        raise ValueError("Empty expression")

    # Validate characters
    for ch in expression:
        if ch not in '0123456789.+-*/(). ':
            # '.' and ' ' are already in the set; re-check cleanly
            pass
    for ch in expression:
        if not (ch.isdigit() or ch in '.+-*/() '):
            raise ValueError(f"Invalid character: {ch}")

    tokens = _tokenize(expression)
    if not tokens:
        raise ValueError("Empty expression")

    parser = _Parser(tokens)
    try:
        result = parser.parse_expr()
    except ValueError:
        raise
    except Exception:
        raise ValueError("Malformed expression")

    if parser.pos != len(parser.tokens):
        raise ValueError("Malformed expression")

    return float(result)


def _tokenize(expression: str):
    tokens = []
    i = 0
    while i < len(expression):
        ch = expression[i]
        if ch == ' ':
            i += 1
            continue
        if ch in '+-*/()':
            tokens.append(ch)
            i += 1
        elif ch.isdigit() or ch == '.':
            j = i
            dot_count = 0
            while j < len(expression) and (expression[j].isdigit() or expression[j] == '.'):
                if expression[j] == '.':
                    dot_count += 1
                    if dot_count > 1:
                        raise ValueError("Malformed expression")
                j += 1
            tokens.append(float(expression[i:j]))
            i = j
        else:
            raise ValueError(f"Invalid character: {ch}")
    return tokens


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
        """expr = term (('+' | '-') term)*"""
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
        """term = factor (('*' | '/') factor)*"""
        left = self.parse_factor()
        while self.peek() in ('*', '/'):
            op = self.consume()
            right = self.parse_factor()
            if op == '*':
                left = left * right
            else:
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                left = left / right
        return left

    def parse_factor(self):
        """factor = NUMBER | '(' expr ')'"""
        tok = self.peek()
        if tok is None:
            raise ValueError("Malformed expression")
        if isinstance(tok, float):
            self.consume()
            return tok
        if tok == '(':
            self.consume()  # consume '('
            val = self.parse_expr()
            if self.peek() != ')':
                raise ValueError("Malformed expression")
            self.consume()  # consume ')'
            return val
        # Unexpected token (e.g., an operator where a number/factor is expected)
        raise ValueError("Malformed expression")
