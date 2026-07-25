# Task: Parse one line of simple CSV

Implement the function:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses a single CSV-style record and returns the list of fields.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- Fields are separated by commas (`,`).
- An empty input string represents one empty field:
  - `parse_csv_line("")` returns `[""]`.
- Empty fields are allowed:
  - Consecutive commas create empty fields between them.
  - A leading comma creates an empty first field.
  - A trailing comma creates an empty final field.
- Unquoted fields:
  - An unquoted field is any field whose first character is not a double quote (`"`).
  - Its value is the exact text up to the next comma or the end of the line.
  - Whitespace is ordinary data and must be preserved; do not trim it.
  - A double quote appearing anywhere inside an unquoted field is invalid and must raise `ValueError`.
- Quoted fields:
  - A quoted field must begin with a double quote (`"`) as the first character of the field.
  - The field continues until a closing double quote.
  - Commas inside quoted fields are part of the field value, not separators.
  - Two consecutive double quotes (`""`) inside a quoted field represent one literal double quote (`"`) in the returned value.
  - A quoted field may be empty, such as `""`.
  - After the closing quote, the next character must be either a comma or the end of the line.
    - Any other character after the closing quote is invalid and must raise `ValueError`.
  - If the line ends before a quoted field is closed, raise `ValueError`.

## Examples

```python
parse_csv_line("a,b,c") == ["a", "b", "c"]
parse_csv_line(",a,,b,") == ["", "a", "", "b", ""]
parse_csv_line('"a,b",c') == ["a,b", "c"]
parse_csv_line('"he said ""hi"""') == ['he said "hi"']
```
