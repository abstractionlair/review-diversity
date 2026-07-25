# Task: Parse a single simple CSV record

Implement the following function in `solution.py`:

```python
def split_quoted_csv(line: str) -> list[str]:
    ...
```

The function parses one CSV-style record string into a list of field strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- The function returns a `list[str]`.
- Fields are separated by commas that are not inside a quoted field.
- The empty input string represents one empty field:
  - `split_quoted_csv("") == [""]`
- Empty fields are allowed:
  - Consecutive commas create empty fields.
  - A trailing comma creates a final empty field.
  - A leading comma creates an initial empty field.
- Unquoted fields:
  - Preserve all characters exactly as written except field-separating commas.
  - Spaces are ordinary characters and must be preserved.
  - A double quote character (`"`) is invalid anywhere inside an unquoted field.
- Quoted fields:
  - A quoted field must begin with `"` as the first character of the field.
  - The field ends at the next unescaped `"`.
  - The surrounding quote characters are not included in the returned field value.
  - Commas inside quoted fields are part of the field value, not separators.
  - Two consecutive double quotes inside a quoted field (`""`) represent one literal double quote character in the returned value.
  - Quoted fields may be empty, so `""` parses as `[""]`.
- After a quoted field closes, the next character must be either a comma or the end of the input.
  - Any other character after the closing quote is invalid, including spaces.
- Invalid CSV syntax must raise `ValueError`.
  - This includes an unterminated quoted field.
  - This includes a quote appearing inside an unquoted field.
  - This includes any non-comma character after the closing quote of a quoted field.
