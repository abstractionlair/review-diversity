# Task: Parse one CSV-style line

Implement the following function in `solution.py`:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses a single CSV-style record and returns its fields as a list of strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- Fields are separated by commas that are not inside quoted fields.
- The empty string represents one empty field:
  - `parse_csv_line("")` must return `[""]`.
- Empty fields are allowed:
  - Consecutive commas create empty fields between them.
  - A trailing comma creates a final empty field.
- Unquoted fields:
  - An unquoted field consists of all characters up to the next comma or the end of the string.
  - Spaces and tabs in unquoted fields must be preserved exactly.
  - A double quote character (`"`) is not allowed anywhere inside an unquoted field. If one appears, raise `ValueError`.
- Quoted fields:
  - A field is quoted only when the first character of the field is a double quote (`"`).
  - The opening and closing quotes are not included in the returned value.
  - Commas inside quoted fields are part of the field value, not separators.
  - Two consecutive double quotes (`""`) inside a quoted field represent one literal double quote (`"`) in the returned value.
  - An empty quoted field (`""`) is valid and returns an empty string.
  - If the end of the input is reached before a quoted field is closed, raise `ValueError`.
- After a quoted field's closing quote:
  - ASCII spaces (`" "`) and tabs (`"\t"`) may appear before the next comma or the end of the string.
  - Those spaces and tabs are ignored and are not included in the returned field value.
  - Any other character after the closing quote and before the next comma or end of string is invalid and must raise `ValueError`.

## Examples

```python
parse_csv_line("a,b,c") == ["a", "b", "c"]
parse_csv_line("a,,b,") == ["a", "", "b", ""]
parse_csv_line('"a,b","he said ""hi"""') == ["a,b", 'he said "hi"']
parse_csv_line('"abc"  \t,def') == ["abc", "def"]
```
