### Sample: `pilot::t2-claude-sonnet-4.6`

- **Generator model:** claude-sonnet-4.6
- **Repairer model:** openai/gpt-5.5 (temp 0.7)
- **Repair iterations to green:** 1
- **Fix size:** 6 changed lines, 1 hunk(s) -> classified `local`
- **Failing tests at gate (pre-repair):** ['tests/test_task.py::test_addition', 'tests/test_task.py::test_decimal_literal', 'tests/test_task.py::test_division', 'tests/test_task.py::test_division_produces_float', 'tests/test_task.py::test_double_parentheses', 'tests/test_task.py::test_double_unary_minus', 'tests/test_task.py::test_leading_dot_decimal', 'tests/test_task.py::test_left_associativity_division', 'tests/test_task.py::test_left_associativity_subtraction', 'tests/test_task.py::test_mixed_precedence_with_parentheses', 'tests/test_task.py::test_multiplication', 'tests/test_task.py::test_nested_parentheses', 'tests/test_task.py::test_no_whitespace', 'tests/test_task.py::test_parentheses_override_precedence', 'tests/test_task.py::test_precedence_mul_over_add', 'tests/test_task.py::test_return_type_is_float', 'tests/test_task.py::test_single_integer', 'tests/test_task.py::test_single_negative', 'tests/test_task.py::test_subtraction', 'tests/test_task.py::test_trailing_dot_decimal', 'tests/test_task.py::test_unary_minus_on_literal', 'tests/test_task.py::test_unary_minus_on_parenthesized_expression', 'tests/test_task.py::test_unary_minus_single_number', 'tests/test_task.py::test_whitespace_tolerance']
- **Consistency judge verdict:** pass (coherent)

**Detectability screen** (task + buggy reference only, no tests):

| model | variant | hit (±3) | hit (exact) | malformed |
|---|---|---|---|---|
| anthropic/claude-haiku-4.5 | explanatory | False | False | False |
| anthropic/claude-haiku-4.5 | point_only | False | False | False |
| openai/gpt-5.5 | explanatory | True | True | False |
| openai/gpt-5.5 | point_only | True | True | False |

**task.md**
````markdown
# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
    ...
```

## Supported Syntax

The expression may contain:
- **Integer and decimal literals** (e.g., `3`, `3.14`, `.5`, `10.`)
- **The four binary operators**: `+`, `-`, `*`, `/`
- **Unary minus** (e.g., `-3`, `-(2+1)`)
- **Parentheses** for grouping (arbitrarily nested)
- **Whitespace** (spaces and tabs) anywhere between tokens — whitespace is ignored

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`
- All binary operators are **left-associative**
- Unary minus has higher precedence than binary operators (it binds tightly to its operand)

## Behavioral Requirements

1. **Basic arithmetic**: `"1 + 2"` → `3.0`, `"10 - 3"` → `7.0`, `"4 * 5"` → `20.0`, `"9 / 4"` → `2.25`
2. **Operator precedence**: `"2 + 3 * 4"` → `14.0` (multiplication before addition)
3. **Left-associativity**: `"10 - 3 - 2"` → `5.0` (not `9.0`); `"8 / 4 / 2"` → `1.0` (not `4.0`)
4. **Parentheses override precedence**: `"(2 + 3) * 4"` → `20.0`
5. **Unary minus on a literal**: `"-5 + 3"` → `-2.0`
6. **Unary minus on a parenthesized sub-expression**: `"-(3 + 2)"` → `-5.0`
7. **Chained unary minus**: `"--5"` → `5.0` (double negation)
8. **Decimal literals**: `"1.5 * 2"` → `3.0`; `".5 + .5"` → `1.0`; `"2. + 1"` → `3.0`
9. **Whitespace tolerance**: `"  3  +  4  "` → `7.0`; `"3+4"` → `7.0`
10. **Division producing a float**: `"1 / 2"` → `0.5`
11. **Nested parentheses**: `"((2 + 3))"` → `5.0`; `"(1 + (2 * (3 + 4)))"` → `15.0`
12. **Mixed precedence with parentheses**: `"2 * (3 + 4) - 1"` → `13.0`
13. **Single number**: `"42"` → `42.0`; `"-7"` → `-7.0`
14. **Invalid input**: if the expression is malformed (e.g., empty string `""`, unmatched parentheses `"(1+2"`, consecutive operators `"1 ++ 2"`, or a bare operator `"*3"`), raise a `ValueError`.

## Return Type

Always returns a `float`. Even if the result is a whole number, it is returned as a `float`.

## Error Handling

Raise `ValueError` with a descriptive message for any malformed input, including:
- Empty string or whitespace-only string
- Unmatched or mismatched parentheses
- Missing operands (e.g., `"1 +"`, `"* 3"`)
- Consecutive binary operators (e.g., `"1 ++ 2"` — note: `"--5"` is valid as double unary minus)
````

**Buggy reference.py (as shown to the blinded reviewer)**
```python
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
```

**Verified minimal fix** (`diff(seed, first-green)`, re-run against the full suite to confirm PASS; seed re-confirmed FAIL)
```diff
diff --git a/solution.py b/solution.py
index 975b6ff..2dec583 100644
--- a/solution.py
+++ b/solution.py
@@ -135,6 +135,8 @@ class _Parser:
                 f"Unexpected operator '{tok}' at position {self.pos}: expected a number or '('"
             )
         try:
-            return float(tok)
+            val = float(tok)
+            self.consume()
+            return val
         except ValueError:
-            raise ValueError(f"Invalid token '{tok}' at position {self.pos}")
+            raise ValueError(f"Invalid token '{tok}' at position {self.pos}")
\ No newline at end of file
```




### Sample: `pilot::t4-gpt-5.5`

- **Generator model:** gpt-5.5
- **Repairer model:** openai/gpt-5.5 (temp 0.7)
- **Repair iterations to green:** 1
- **Fix size:** 2 changed lines, 1 hunk(s) -> classified `local`
- **Failing tests at gate (pre-repair):** ['tests/test_task.py::test_consecutive_and_trailing_delimiters_create_empty_fields', 'tests/test_task.py::test_custom_delimiter_is_supported', 'tests/test_task.py::test_doubled_quotes_inside_quoted_field_become_literal_quote', 'tests/test_task.py::test_empty_line_is_one_empty_field', 'tests/test_task.py::test_empty_quoted_field_and_whitespace_are_preserved', 'tests/test_task.py::test_quoted_field_may_contain_delimiter', 'tests/test_task.py::test_splits_basic_unquoted_fields']
- **Consistency judge verdict:** pass (coherent)

**Detectability screen** (task + buggy reference only, no tests):

| model | variant | hit (±3) | hit (exact) | malformed |
|---|---|---|---|---|
| anthropic/claude-haiku-4.5 | explanatory | True | True | False |
| anthropic/claude-haiku-4.5 | point_only | True | True | False |
| openai/gpt-5.5 | explanatory | True | True | False |
| openai/gpt-5.5 | point_only | True | True | False |

**task.md**
````markdown
# Task: Split a single delimited record with CSV-style quoting

Implement the following function in `solution.py`:

```python
def split_record(line: str, delimiter: str = ",") -> list[str]:
    ...
```

The function parses one record string into fields, using a one-character delimiter and CSV-style double-quote escaping.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- `delimiter` must be a `str`.
  - If `delimiter` is not a `str`, raise `TypeError`.
- `delimiter` must be exactly one character long.
  - If it is empty or longer than one character, raise `ValueError`.
- `delimiter` must not be a double quote (`"`), newline (`"\n"`), or carriage return (`"\r"`).
  - If it is any of those characters, raise `ValueError`.
- `line` represents exactly one record and must not contain newline (`"\n"`) or carriage return (`"\r"`) characters.
  - If either appears anywhere in `line`, raise `ValueError`.

Parsing rules:

- Fields are separated by the delimiter.
- An empty input string represents one empty field and must return `[""]`.
- Consecutive delimiters represent empty fields between them.
- A delimiter at the end of the line represents a final empty field.
- Whitespace is ordinary data and must not be stripped or ignored.
- A field is quoted only if its first character is a double quote (`"`).
- In a quoted field:
  - The opening quote is not part of the returned field value.
  - The field continues until a closing unescaped double quote.
  - A doubled quote sequence (`""`) represents one literal double quote in the returned field value.
  - Delimiters inside the quoted field are literal data, not separators.
  - Quoted fields may be empty.
- After a quoted field closes, the next character must be either the delimiter or the end of the line.
  - Any other character, including whitespace, after the closing quote is invalid and must raise `ValueError`.
- In an unquoted field:
  - Characters are read until the delimiter or end of line.
  - A double quote character is not allowed anywhere in an unquoted field and must raise `ValueError`.
- If a quoted field is opened but no closing quote is found, raise `ValueError`.

The function must return a `list[str]` containing the parsed field values.
````

**Buggy reference.py (as shown to the blinded reviewer)**
```python
__all__ = ["split_record"]


def split_record(line: str, delimiter: str = ",") -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")
    if not isinstance(delimiter, str):
        raise TypeError("delimiter must be a str")
    if len(delimiter) != 1:
        raise ValueError("delimiter must be exactly one character")
    if delimiter in {'"', "\n", "\r"}:
        raise ValueError("delimiter must not be quote, newline, or carriage return")
    if "\n" in line or "\r" in line:
        raise ValueError("line must not contain newline or carriage return")

    fields: list[str] = []
    i = 0
    n = len(line)

    while True:
        if i == n:
            fields.append("")
            break

        if line[i] == '"':
            i += 1
            chars: list[str] = []

            while i < n:
                char = line[i]

                if char == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        chars.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    chars.append(char)
                    i += 1
            else:
                raise ValueError("unterminated quoted field")

            if i == n:
                fields.append("".join(chars))
                break

            if line[i] != delimiter:
                raise ValueError("unexpected character after closing quote")

            fields.append("".join(chars))
            i += 1
            continue

        chars = []
        while i < n and line[i] != delimiter:
            if line[i] == '"':
                raise ValueError("quote inside unquoted field")
            chars.append(line[i])
            i += 1

        fields.append("".join(chars))

        if i == n:
            break

        i += 1
```

**Verified minimal fix** (`diff(seed, first-green)`, re-run against the full suite to confirm PASS; seed re-confirmed FAIL)
```diff
diff --git a/solution.py b/solution.py
index 9ddaaa3..4ee90fa 100644
--- a/solution.py
+++ b/solution.py
@@ -66,3 +66,5 @@ def split_record(line: str, delimiter: str = ",") -> list[str]:
             break
 
         i += 1
+
+    return fields
\ No newline at end of file
```




### Sample: `pilot_refreject::t18-claude-sonnet-4.6`

- **Generator model:** claude-sonnet-4.6
- **Repairer model:** openai/gpt-5.5 (temp 0.7)
- **Repair iterations to green:** 1
- **Fix size:** 4 changed lines, 2 hunk(s) -> classified `local`
- **Failing tests at gate (pre-repair):** ['tests/test_task.py::test_division_by_zero_raises']
- **Consistency judge verdict:** pass (coherent)

**Detectability screen** (task + buggy reference only, no tests):

| model | variant | hit (±3) | hit (exact) | malformed |
|---|---|---|---|---|
| anthropic/claude-haiku-4.5 | explanatory | False | False | False |
| anthropic/claude-haiku-4.5 | point_only | False | False | False |
| openai/gpt-5.5 | explanatory | True | True | False |
| openai/gpt-5.5 | point_only | False | False | False |

**task.md**
````markdown
# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns the result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Operations

The expression may contain:
- Non-negative integer and decimal literals (e.g., `3`, `4.5`, `0.25`)
- The four binary operators: `+`, `-`, `*`, `/`
- Parentheses `(` and `)` for grouping
- Whitespace (spaces) anywhere between tokens — whitespace must be ignored

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`
- All operators are **left-associative**
- Parentheses override precedence in the standard way

## Return Type

Return a `float`. Even if the result is a whole number, return it as a `float` (e.g., `6.0`, not `6`).

## Error Behavior

- If `expression` is an empty string or contains only whitespace, raise `ValueError` with the message `"Empty expression"`.
- If `expression` contains any character that is not a digit, `.`, `+`, `-`, `*`, `/`, `(`, `)`, or space, raise `ValueError` with the message `"Invalid character: <char>"` where `<char>` is the offending character (the first one found, left to right).
- If the expression is syntactically malformed (e.g., mismatched parentheses, two consecutive operators, missing operand), raise `ValueError` with the message `"Malformed expression"`.
- Division by zero should raise `ZeroDivisionError`.

## Behavioral Requirements

1. Basic addition: `"1 + 2"` → `3.0`
2. Basic subtraction: `"10 - 3"` → `7.0`
3. Basic multiplication: `"3 * 4"` → `12.0`
4. Basic division: `"8 / 2"` → `4.0`
5. Operator precedence: `"2 + 3 * 4"` → `14.0` (multiplication before addition)
6. Left-associativity of subtraction: `"10 - 3 - 2"` → `5.0` (not `9.0`)
7. Left-associativity of division: `"24 / 4 / 2"` → `3.0` (not `12.0`)
8. Parentheses override precedence: `"(2 + 3) * 4"` → `20.0`
9. Nested parentheses: `"((2 + 3) * (1 + 1))"` → `10.0`
10. Decimal literals: `"1.5 + 2.5"` → `4.0`
11. Mixed precedence with parentheses: `"2 * (3 + 4) - 1"` → `13.0`
12. Expression with no spaces: `"3+4*2"` → `11.0`
13. Single number: `"42"` → `42.0`
14. Single decimal number: `"3.14"` → `3.14`
15. Empty string raises `ValueError("Empty expression")`
16. Whitespace-only string raises `ValueError("Empty expression")`
17. Invalid character (e.g., `"3 ^ 2"`) raises `ValueError("Invalid character: ^")`
18. Mismatched parentheses (e.g., `"(1 + 2"`) raises `ValueError("Malformed expression")`
19. Consecutive operators (e.g., `"1 ++ 2"`) raises `ValueError("Malformed expression")`
20. Division by zero (e.g., `"1 / 0"`) raises `ZeroDivisionError`
21. Complex expression: `"3.5 * 2 + (10 - 4) / 3"` → `9.0`
````

**Buggy reference.py (as shown to the blinded reviewer)**
```python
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
```

**Verified minimal fix** (`diff(seed, first-green)`, re-run against the full suite to confirm PASS; seed re-confirmed FAIL)
```diff
diff --git a/solution.py b/solution.py
index ca02095..23114d8 100644
--- a/solution.py
+++ b/solution.py
@@ -30,6 +30,8 @@ def evaluate(expression: str) -> float:
         result = parser.parse_expr()
     except ValueError:
         raise
+    except ZeroDivisionError:
+        raise
     except Exception:
         raise ValueError("Malformed expression")
 
@@ -123,4 +125,4 @@ class _Parser:
             self.consume()  # consume ')'
             return val
         # Unexpected token (e.g., an operator where a number/factor is expected)
-        raise ValueError("Malformed expression")
+        raise ValueError("Malformed expression")
\ No newline at end of file
```




### Sample: `pilot_refreject::t20-claude-sonnet-4.6`

- **Generator model:** claude-sonnet-4.6
- **Repairer model:** openai/gpt-5.5 (temp 0.7)
- **Repair iterations to green:** 1
- **Fix size:** 6 changed lines, 1 hunk(s) -> classified `local`
- **Failing tests at gate (pre-repair):** ['tests/test_task.py::test_addition', 'tests/test_task.py::test_combined_operations_left_to_right', 'tests/test_task.py::test_floating_point_literals', 'tests/test_task.py::test_nested_parentheses', 'tests/test_task.py::test_operator_precedence_mul_over_add', 'tests/test_task.py::test_parentheses_override_precedence', 'tests/test_task.py::test_return_type_is_float', 'tests/test_task.py::test_subtraction_left_associative', 'tests/test_task.py::test_true_division', 'tests/test_task.py::test_unary_minus_after_binary_operator', 'tests/test_task.py::test_unary_minus_on_literal', 'tests/test_task.py::test_unary_minus_on_parenthesized_group', 'tests/test_task.py::test_whitespace_ignored']
- **Consistency judge verdict:** pass (coherent)

**Detectability screen** (task + buggy reference only, no tests):

| model | variant | hit (±3) | hit (exact) | malformed |
|---|---|---|---|---|
| anthropic/claude-haiku-4.5 | explanatory | False | False | False |
| anthropic/claude-haiku-4.5 | point_only | False | False | False |
| openai/gpt-5.5 | explanatory | False | False | False |
| openai/gpt-5.5 | point_only | False | False | False |

**task.md**
````markdown
# Task: Tokenize and Evaluate a Simple Arithmetic Expression

## Overview

Implement a function `evaluate(expression: str) -> float` that parses and evaluates a string containing a simple arithmetic expression and returns its numeric result as a `float`.

## Function Signature

```python
def evaluate(expression: str) -> float:
```

## Supported Syntax

- **Operands**: Integer and floating-point numeric literals (e.g., `3`, `42`, `3.14`, `0.5`).
- **Operators**: `+` (addition), `-` (subtraction), `*` (multiplication), `/` (division).
- **Parentheses**: `(` and `)` for grouping sub-expressions.
- **Whitespace**: Any amount of whitespace (spaces, tabs) may appear between tokens; it must be ignored.
- **Unary minus**: A leading `-` sign may appear before a number or a parenthesized sub-expression (e.g., `-3`, `-(2+1)`).

## Operator Precedence and Associativity

- `*` and `/` have higher precedence than `+` and `-`.
- All four operators are **left-associative**.
- Parentheses override precedence in the standard way.

## Return Type

Always return a `float`, even when the mathematical result is a whole number (e.g., `evaluate("2 + 3")` returns `5.0`).

## Error Behavior

- Raise `ValueError` with a non-empty message for any of the following:
  - Empty or whitespace-only input string.
  - Unbalanced parentheses (too many opening or too many closing).
  - An operator without a right-hand operand (e.g., `"3 +"`).
  - An operator without a left-hand operand in a binary context (e.g., `"* 3"`).
  - Division by zero (e.g., `"6 / 0"`).
  - Any unrecognized character in the expression.

## Behavioral Requirements

1. `evaluate("2 + 3")` → `5.0`
2. `evaluate("10 - 3 - 2")` → `5.0` (left-associative subtraction)
3. `evaluate("2 + 3 * 4")` → `14.0` (multiplication before addition)
4. `evaluate("(2 + 3) * 4")` → `20.0` (parentheses override precedence)
5. `evaluate("10 / 4")` → `2.5` (true division)
6. `evaluate("-3 + 5")` → `2.0` (unary minus on a literal)
7. `evaluate("-(2 + 3)")` → `-5.0` (unary minus on a parenthesized group)
8. `evaluate("  6  *  7  ")` → `42.0` (whitespace is ignored)
9. `evaluate("((2 + 3) * (4 - 1))")` → `15.0` (nested parentheses)
10. `evaluate("1.5 + 2.5")` → `4.0` (floating-point literals)
11. `evaluate("3 * -2")` → `-6.0` (unary minus after a binary operator)
12. `evaluate("")` raises `ValueError` (empty input)
13. `evaluate("   ")` raises `ValueError` (whitespace-only input)
14. `evaluate("(1 + 2")` raises `ValueError` (unbalanced opening parenthesis)
15. `evaluate("1 + 2)")` raises `ValueError` (unbalanced closing parenthesis)
16. `evaluate("6 / 0")` raises `ValueError` (division by zero)
17. `evaluate("3 +")` raises `ValueError` (missing right operand)
18. `evaluate("* 3")` raises `ValueError` (missing left operand at start)
19. `evaluate("1 @ 2")` raises `ValueError` (unrecognized character)
20. `evaluate("2 * (3 + 4) / 7")` → `2.0` (combined operations, left-to-right)
````

**Buggy reference.py (as shown to the blinded reviewer)**
```python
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
```

**Verified minimal fix** (`diff(seed, first-green)`, re-run against the full suite to confirm PASS; seed re-confirmed FAIL)
```diff
diff --git a/solution.py b/solution.py
index 7f84632..81f55c9 100644
--- a/solution.py
+++ b/solution.py
@@ -137,6 +137,8 @@ class _Parser:
 
         # Numeric literal
         try:
-            return float(tok)
+            value = float(tok)
+            self._consume()
+            return value
         except ValueError:
-            raise ValueError(f"Unexpected token: '{tok}'")
+            raise ValueError(f"Unexpected token: '{tok}'")
\ No newline at end of file
```




### Sample: `batch2::t25-claude-sonnet-4.6`

- **Generator model:** claude-sonnet-4.6
- **Repairer model:** openai/gpt-5.5 (temp 0.7)
- **Repair iterations to green:** 1
- **Fix size:** 59 changed lines, 1 hunk(s) -> classified `structural`
- **Failing tests at gate (pre-repair):** ['tests/test_task.py::test_roundtrip']
- **Consistency judge verdict:** pass (coherent)

**Detectability screen** (task + buggy reference only, no tests):

| model | variant | hit (±3) | hit (exact) | malformed |
|---|---|---|---|---|
| anthropic/claude-haiku-4.5 | explanatory | True | False | False |
| anthropic/claude-haiku-4.5 | point_only | True | False | False |
| openai/gpt-5.5 | explanatory | True | True | False |
| openai/gpt-5.5 | point_only | True | True | False |

**task.md**
````markdown
# Task: Decode a Run-Length Encoded String

## Overview

Implement two functions: `rle_encode` and `rle_decode` for run-length encoding and decoding of strings.

Run-length encoding (RLE) compresses consecutive repeated characters into a count followed by the character. For example, `"aaabbc"` encodes to `"3a2b1c"`.

## Function Signatures

```python
def rle_encode(s: str) -> str:
    ...

def rle_decode(s: str) -> str:
    ...
```

## What each function must do

### `rle_encode(s: str) -> str`

- Given a plain string `s`, return its run-length encoded form.
- Each run of one or more consecutive identical characters is encoded as the **integer count** immediately followed by the **character**.
- The count is always written (even if it is 1).
- Characters in the input may be any printable ASCII character, including digits and spaces.
- If `s` is empty, return `""`.

**Examples:**
- `"aaabbc"` → `"3a2b1c"`
- `"a"` → `"1a"`
- `"aabb"` → `"2a2b"`
- `""` → `""`
- `"abc"` → `"1a1b1c"`

### `rle_decode(s: str) -> str`

- Given a run-length encoded string `s` (as produced by `rle_encode`), return the original decoded string.
- The encoded string consists of one or more groups, each group being a positive integer (one or more digits) followed by exactly one character.
- Repeat the character the specified number of times.
- If `s` is empty, return `""`.
- If the encoded string is malformed (does not match the expected pattern of integer+character groups), raise a `ValueError`.

**Examples:**
- `"3a2b1c"` → `"aaabbc"`
- `"1a"` → `"a"`
- `"10z"` → `"zzzzzzzzzz"` (ten z's)
- `""` → `""`
- `"3a2b"` → `"aaabb"`

## Behavioral Requirements

1. **Encode empty string**: `rle_encode("")` returns `""`.
2. **Decode empty string**: `rle_decode("")` returns `""`.
3. **Encode single character**: `rle_encode("a")` returns `"1a"`.
4. **Decode single run of 1**: `rle_decode("1a")` returns `"a"`.
5. **Encode all same characters**: `rle_encode("aaaa")` returns `"4a"`.
6. **Encode all distinct characters**: `rle_encode("abcd")` returns `"1a1b1c1d"`.
7. **Encode mixed runs**: `rle_encode("aaabbc")` returns `"3a2b1c"`.
8. **Decode multi-digit counts**: `rle_decode("10z")` returns `"z" * 10`.
9. **Encode/decode roundtrip**: For any non-empty string of printable ASCII characters, `rle_decode(rle_encode(s))` returns `s`.
10. **Decode raises ValueError on malformed input**: `rle_decode("abc")` raises `ValueError` because `"abc"` does not start with a digit.
11. **Decode raises ValueError when string ends with digits**: `rle_decode("3a2")` raises `ValueError` because the trailing `"2"` has no following character.
12. **Encode string with digit characters**: `rle_encode("111")` returns `"31"` (three ones).
13. **Decode handles string containing digit characters**: `rle_decode("31")` returns `"111"` (three ones).
14. **Encode string with spaces**: `rle_encode("a  b")` returns `"1a2 1b"`.
15. **Decode string with spaces**: `rle_decode("1a2 1b")` returns `"a  b"`.
````

**Buggy reference.py (as shown to the blinded reviewer)**
```python
import re


def rle_encode(s: str) -> str:
    """Encode a string using run-length encoding."""
    if not s:
        return ""

    result = []
    current_char = s[0]
    count = 1

    for char in s[1:]:
        if char == current_char:
            count += 1
        else:
            result.append(str(count) + current_char)
            current_char = char
            count = 1

    # Don't forget the last run
    result.append(str(count) + current_char)

    return "".join(result)


def rle_decode(s: str) -> str:
    """Decode a run-length encoded string."""
    if not s:
        return ""

    # Validate and parse: must be one or more groups of (digits)(single char)
    # We use a regex to match the entire string
    pattern = re.compile(r'^(\d+)([\s\S])$')
    full_pattern = re.compile(r'^(\d+[\s\S])+$')

    if not full_pattern.match(s):
        raise ValueError(f"Malformed RLE string: {s!r}")

    # Parse groups
    group_pattern = re.compile(r'(\d+)([\s\S])')
    result = []
    pos = 0
    while pos < len(s):
        m = group_pattern.match(s, pos)
        if m is None:
            raise ValueError(f"Malformed RLE string at position {pos}: {s!r}")
        count = int(m.group(1))
        char = m.group(2)
        result.append(char * count)
        pos = m.end()

    return "".join(result)
```

**Verified minimal fix** (`diff(seed, first-green)`, re-run against the full suite to confirm PASS; seed re-confirmed FAIL)
```diff
diff --git a/solution.py b/solution.py
index d6fe56c..718c326 100644
--- a/solution.py
+++ b/solution.py
@@ -37,17 +37,54 @@ def rle_decode(s: str) -> str:
     if not full_pattern.match(s):
         raise ValueError(f"Malformed RLE string: {s!r}")
 
-    # Parse groups
-    group_pattern = re.compile(r'(\d+)([\s\S])')
+    def parse(canonical=True):
+        memo = {}
+
+        def helper(pos, prev_char):
+            key = (pos, prev_char)
+            if key in memo:
+                return memo[key]
+            if pos == len(s):
+                return []
+
+            if pos >= len(s) or not s[pos].isdigit():
+                memo[key] = None
+                return None
+
+            best = None
+            for char_pos in range(pos + 1, len(s)):
+                if not s[pos:char_pos].isdigit():
+                    break
+
+                count = int(s[pos:char_pos])
+                char = s[char_pos]
+
+                if count <= 0:
+                    continue
+                if canonical and prev_char is not None and char == prev_char:
+                    continue
+
+                rest = helper(char_pos + 1, char)
+                if rest is None:
+                    continue
+
+                candidate = [(count, char)] + rest
+                if best is None or len(candidate) > len(best):
+                    best = candidate
+
+            memo[key] = best
+            return best
+
+        return helper(0, None)
+
+    groups = parse(canonical=True)
+    if groups is None:
+        groups = parse(canonical=False)
+    if groups is None:
+        raise ValueError(f"Malformed RLE string: {s!r}")
+
     result = []
-    pos = 0
-    while pos < len(s):
-        m = group_pattern.match(s, pos)
-        if m is None:
-            raise ValueError(f"Malformed RLE string at position {pos}: {s!r}")
-        count = int(m.group(1))
-        char = m.group(2)
+    for count, char in groups:
         result.append(char * count)
-        pos = m.end()
 
-    return "".join(result)
+    return "".join(result)
\ No newline at end of file
```




