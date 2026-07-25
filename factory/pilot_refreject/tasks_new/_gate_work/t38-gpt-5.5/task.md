# Task: Parse a single CSV line

Implement the function:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses one CSV record represented as a single string and returns the fields as a list of strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- The comma character `,` separates fields.
- The empty input string `""` represents one empty field and must return `[""]`.
- Empty fields are allowed:
  - Leading commas create leading empty fields.
  - Consecutive commas create empty fields between them.
  - A trailing comma creates a final empty field.
- Unquoted fields:
  - An unquoted field consists of all characters up to the next comma or the end of the line.
  - Characters are preserved exactly; do not trim whitespace.
  - A double quote character `"` is not allowed anywhere inside an unquoted field.
  - If a double quote appears inside an unquoted field, raise `ValueError`.
- Quoted fields:
  - A field is quoted only when its first character is a double quote `"`.
  - The opening and closing quote characters are not included in the returned field value.
  - Commas inside a quoted field are literal characters, not separators.
  - Two consecutive double quotes `""` inside a quoted field represent one literal double quote character in the returned value.
  - A quoted field may be empty, for example `""` parses as `[""]`.
  - After the closing quote of a quoted field, the next character must be either a comma or the end of the line.
  - If any other character appears after the closing quote before a comma or end of line, raise `ValueError`.
  - If the line ends before a quoted field is closed, raise `ValueError`.
- The function must not perform file I/O and must not depend on any third-party libraries.
