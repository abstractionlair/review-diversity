# Task: Parse a single CSV record

Implement a function that parses one comma-separated value (CSV) record into its fields.

## Function signature

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

## Return value

Return a list of strings, one string per field in the input record.

## Behavioral requirements

- The input delimiter is a comma character: `,`.
- Empty input represents one empty field:
  - `parse_csv_line("")` returns `[""]`.
- Empty fields are valid:
  - Consecutive commas create empty fields between them.
  - A trailing comma creates an empty final field.
  - A leading comma creates an empty first field.
- Unquoted fields:
  - Contain all characters exactly as written except delimiters.
  - Leading and trailing whitespace must be preserved; do not trim fields.
  - A double quote character (`"`) is not allowed inside an unquoted field.
- Quoted fields:
  - A quoted field begins with `"` as the very first character of the field.
  - A quoted field ends at the next unescaped `"`.
  - Commas inside quoted fields are literal characters, not delimiters.
  - An empty quoted field `""` is valid and represents the empty string.
  - Inside a quoted field, two consecutive double quotes `""` represent one literal double quote character.
- After a quoted field closes, the next character must be either a comma delimiter or the end of the input.
- Error behavior:
  - If `line` is not a `str`, raise `TypeError`.
  - If a quoted field is not closed before the end of input, raise `ValueError`.
  - If a double quote appears inside an unquoted field, raise `ValueError`.
  - If any character other than a comma appears after the closing quote of a quoted field, raise `ValueError`.
