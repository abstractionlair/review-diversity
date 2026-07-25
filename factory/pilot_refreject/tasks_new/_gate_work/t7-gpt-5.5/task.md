# Task: Parse a single CSV-style line

Implement the function:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses one comma-separated line and returns its fields as a list of strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- Commas separate fields, except when the comma appears inside a quoted field.
- The empty input string `""` represents one empty field and must return `[""]`.
- Empty fields are valid:
  - A leading comma creates an empty first field.
  - A trailing comma creates an empty last field.
  - Consecutive commas create empty fields between them.
- Unquoted fields:
  - Preserve all characters exactly, including spaces.
  - End at a comma or the end of the line.
  - Must not contain the double quote character (`"`). If a quote appears in an unquoted field, raise `ValueError`.
- Quoted fields:
  - A field is quoted only when the first character of the field is a double quote (`"`).
  - The opening and closing quotes are not included in the returned field value.
  - Commas and spaces inside quoted fields are part of the field value.
  - An empty quoted field such as `""` is valid and returns `""`.
  - A literal double quote inside a quoted field is written as two consecutive double quotes (`""`) and becomes one double quote in the returned value.
  - If a quoted field is not closed before the end of the line, raise `ValueError`.
  - After the closing quote of a quoted field, the next character must be either a comma or the end of the line. If any other character appears, raise `ValueError`.
