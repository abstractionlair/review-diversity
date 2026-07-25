# Task: Parse a single CSV record

Implement the following function:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function must parse exactly one CSV record and return its fields as a list of strings. It must use a comma (`,`) as the field separator and double quotes (`"`) for quoted fields.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- The input represents exactly one record.
  - If `line` contains `"\n"` or `"\r"` anywhere, raise `ValueError`.
- An empty input string represents one empty field:
  - `parse_csv_line("")` must return `[""]`.
- Commas separate fields.
  - Consecutive commas create empty fields.
  - A leading comma creates an empty first field.
  - A trailing comma creates an empty last field.
- Unquoted fields:
  - Contain all characters exactly as written up to the next comma or end of string.
  - Whitespace is significant and must not be stripped.
  - A double quote character is not allowed inside an unquoted field; if one appears, raise `ValueError`.
- Quoted fields:
  - A quoted field starts only when the first character of the field is a double quote.
  - Inside a quoted field, commas are literal data and do not separate fields.
  - Inside a quoted field, a literal double quote is represented by two consecutive double quotes (`""`).
  - A quoted field ends at the next non-escaped double quote.
  - After the closing quote, the next character must be either a comma or the end of the string.
    - Any other character, including whitespace, after a closing quote must raise `ValueError`.
  - If the input ends before a quoted field is closed, raise `ValueError`.

## Examples

```python
parse_csv_line("a,b,c") == ["a", "b", "c"]
parse_csv_line(",a,,b,") == ["", "a", "", "b", ""]
parse_csv_line('"a,b",c') == ["a,b", "c"]
parse_csv_line('"He said ""hi""",ok') == ['He said "hi"', "ok"]
parse_csv_line("  a  , b ") == ["  a  ", " b "]
```
