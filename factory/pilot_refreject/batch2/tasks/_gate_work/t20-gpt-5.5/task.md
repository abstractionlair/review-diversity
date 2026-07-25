# Task: Parse one CSV line

Implement a function:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses a single CSV-style record and returns its fields as a list of strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- Fields are separated by commas (`,`).
- An empty input string represents one empty field:
  - `parse_csv_line("")` returns `[""]`.
- Empty fields must be preserved:
  - Consecutive commas create empty fields between them.
  - A trailing comma creates a final empty field.
- Unquoted fields:
  - Contain all characters literally except comma and double quote.
  - May contain spaces, and spaces must not be stripped.
  - If a double quote (`"`) appears anywhere in an unquoted field, raise `ValueError`.
- Quoted fields:
  - A field is quoted only when the first character of the field is a double quote (`"`).
  - The opening quote is not part of the returned value.
  - The quoted field ends at the next unescaped double quote.
  - Inside a quoted field, two consecutive double quotes (`""`) represent one literal double quote in the returned value.
  - Commas inside quoted fields are literal characters, not separators.
  - After the closing quote, the next character must be either a comma or the end of the line.
  - If any other character appears after a closing quote, raise `ValueError`.
  - If the line ends before a quoted field is closed, raise `ValueError`.
- Return the parsed fields as `list[str]`.
