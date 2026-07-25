# Task: Parse a single CSV line

Implement the following function in `solution.py`:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses one comma-separated-values (CSV) record and returns its fields as a list of strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- The comma character `,` separates fields when it appears outside quoted fields.
- The double quote character `"` is used for quoted fields.
- A quoted field starts only when `"` is the first character of a field, either at the beginning of `line` or immediately after a comma.
- Inside a quoted field:
  - Commas are literal characters, not separators.
  - Two consecutive double quotes `""` represent one literal double quote character in the resulting field.
  - A single double quote closes the quoted field.
- After a quoted field is closed, the next character must be either a comma or the end of the line.
  - Any other character after a closing quote is invalid and must raise `ValueError`.
- Unquoted fields:
  - May contain any characters except comma and double quote.
  - Are not stripped or trimmed; spaces are preserved exactly.
  - If a double quote appears inside an unquoted field, raise `ValueError`.
- Empty fields are valid.
  - An empty input string `""` represents one empty field: `[""]`.
  - Consecutive commas create empty fields.
  - A trailing comma creates a final empty field.
- A quoted empty field, written as `""`, represents an empty string.
- If a quoted field is not closed before the end of the line, raise `ValueError`.
- The function parses exactly one line and performs no filesystem, network, or standard input/output operations.
