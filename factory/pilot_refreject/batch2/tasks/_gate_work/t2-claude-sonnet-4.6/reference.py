"""
Reference implementation for the evaluate() function.
Parses and evaluates a simple arithmetic expression using a recursive descent parser.

Grammar:
    expr   := term (('+' | '-') term)*
    term   := factor (('*' | '/') factor)*
    factor := '-' factor | '(' expr ')' | NUMBER
    NUMBER := [0-9]* ('.' [0-9]*)? | '.' [0-9]+
"""

import re


def evaluate(expression: str) -> float:
    """Parse and evaluate a simple arithmetic expression string."""
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Expression must be a non-empty string.")

    # Validate characters
    valid_pattern = re.compile(r'^[\d\.\+\-\*\/\(\)\s]+$')
    if not valid_pattern.match(expression):
        raise ValueError(f"Invalid characters in expression: {expression!r}")

    tokens = _tokenize(expression)
    parser = _Parser(tokens)
    result = parser.parse_expr()
    if parser.pos != len(parser.tokens):
        raise ValueError("Unexpected token at end of expression.")
    return float(result)


def _tokenize(expression: str):
    """Convert the expression string into a list of tokens."""
    token_pattern = re.compile(
        r'\s*(?:'
        r'(\d+\.?\d*|\.\d+)'   # NUMBER: integer, decimal, or leading-dot decimal
        r'|([+\-*/])'           # OPERATOR
        r'|(\()'                # LPAREN
        r'|(\))'                # RPAREN
        r')\s*'
    )
    tokens = []
    pos = 0
    while pos < len(expression):
        match = token_pattern.match(expression, pos)
        if match is None or match.group(0).strip() == '' and match.end() == pos:
            # Check if we're just at whitespace at end
            rest = expression[pos:]
            if rest.strip() == '':
                break
            raise ValueError(f"Unexpected character at position {pos}: {expression[pos]!r}")
        if match.group(1) is not None:
            tokens.append(('NUMBER', float(match.group(1))))
        elif match.group(2) is not None:
            tokens.append(('OP', match.group(2)))
        elif match.group(3) is not None:
            tokens.append(('LPAREN', '('))
        elif match.group(4) is not None:
            tokens.append(('RPAREN', ')'))
        pos = match.end()
    return tokens


class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected_type=None, expected_value=None):
        token = self.peek()
        if token is None:
            raise ValueError("Unexpected end of expression.")
        if expected_type is not None and token[0] != expected_type:
            raise ValueError(f"Expected {expected_type}, got {token}")
        if expected_value is not None and token[1] != expected_value:
            raise ValueError(f"Expected {expected_value!r}, got {token[1]!r}")
        self.pos += 1
        return token

    def parse_expr(self):
        """expr := term (('+' | '-') term)*"""
        left = self.parse_term()
        while True:
            token = self.peek()
            if token is not None and token[0] == 'OP' and token[1] in ('+', '-'):
                self.consume()
                right = self.parse_term()
                if token[1] == '+':
                    left = left + right
                else:
                    left = left - right
            else:
                break
        return left

    def parse_term(self):
        """term := factor (('*' | '/') factor)*"""
        left = self.parse_factor()
        while True:
            token = self.peek()
            if token is not None and token[0] == 'OP' and token[1] in ('*', '/'):
                self.consume()
                right = self.parse_factor()
                if token[1] == '*':
                    left = left * right
                else:
                    if right == 0.0:
                        raise ZeroDivisionError("Division by zero.")
                    left = left / right
            else:
                break
        return left

    def parse_factor(self):
        """factor := '-' factor | '(' expr ')' | NUMBER"""
        token = self.peek()
        if token is None:
            raise ValueError("Unexpected end of expression in factor.")

        # Unary minus
        if token[0] == 'OP' and token[1] == '-':
            self.consume()
            operand = self.parse_factor()
            return -operand

        # Parenthesized expression
        if token[0] == 'LPAREN':
            self.consume('LPAREN')
            value = self.parse_expr()
            close = self.peek()
            if close is None or close[0] != 'RPAREN':
                raise ValueError("Missing closing parenthesis.")
            self.consume('RPAREN')
            return value

        # Number literal
        if token[0] == 'NUMBER':
            self.consume('NUMBER')
            return token[1]

        raise ValueError(f"Unexpected token in factor: {token}")
