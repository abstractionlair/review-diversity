# Task: Parse one CSV record

Implement the following function in `solution.py`:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses exactly one CSV record and returns its fields as a list of strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- The input represents a single physical CSV line.
  - If `line` contains `"\n"` or `"\r"` anywhere, raise `ValueError`.
- Fields are separated by commas.
- An empty input string represents one empty field:
  - `parse_csv_line("")` returns `[""]`.
- Empty fields are allowed:
  - Consecutive commas create empty fields between them.
  - A leading comma creates an empty first field.
  - A trailing comma creates an empty last field.
- Unquoted fields:
  - Contain all characters up to the next comma or end of input.
  - Preserve spaces and other ordinary characters exactly.
  - Must not contain a double quote character (`"`). If a double quote appears inside an unquoted field, raise `ValueError`.
- Quoted fields:
  - A quoted field begins with `"` only when the `"` is the first character of the field.
  - The outer quotes are not included in the returned value.
  - Commas inside quoted fields are part of the field value, not separators.
  - A pair of consecutive double quotes (`""`) inside a quoted field represents one literal double quote in the returned value.
  - A quoted field must have a closing quote. If it does not, raise `ValueError`.
  - After the closing quote of a quoted field, the next character must be either a comma or the end of the input. Any other character, including a space, is invalid and must raise `ValueError`.
- The function must not skip, trim, or normalize whitespace. Spaces are ordinary characters except that spaces after a closing quote are invalid as described above.

## Examples

```python
parse_csv_line("a,b,c") == ["a", "b", "c"]
parse_csv_line("") == [""]
parse_csv_line("a,,b,") == ["a", "", "b", ""]
parse_csv_line('"a,b",c') == ["a,b", "c"]
parse_csv_line('"a ""quote""",x') == ['a "quote"', "x"]
```
