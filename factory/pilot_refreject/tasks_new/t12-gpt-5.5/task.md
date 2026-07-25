# Task: Parse one simple CSV record

Implement the following function in `solution.py`:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses a single comma-separated record and returns its fields as a list of strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a string, raise `TypeError`.
- Commas separate fields only when the comma is outside a quoted field.
- Empty fields are valid.
  - An empty input string represents one empty field: `[""]`.
  - Leading, consecutive, and trailing commas create empty fields.
- Unquoted fields:
  - Are returned exactly as written.
  - Spaces and other non-special characters must be preserved.
  - A double quote character `"` is not allowed inside an unquoted field; raise `ValueError` if this occurs.
- Quoted fields:
  - A quoted field begins with `"` only when that quote is the first character of the field.
  - A quoted field ends at the next unescaped `"`.
  - Inside a quoted field, a pair of double quotes `""` represents one literal double quote character in the returned field.
  - Commas inside quoted fields are part of the field value, not separators.
  - Quoted fields may be empty.
- After the closing quote of a quoted field, the next character must be either a comma or the end of the input.
  - If any other character appears after a closing quote, raise `ValueError`.
- If the input ends while still inside a quoted field, raise `ValueError`.
- For all `ValueError` cases, no specific error message is required.
