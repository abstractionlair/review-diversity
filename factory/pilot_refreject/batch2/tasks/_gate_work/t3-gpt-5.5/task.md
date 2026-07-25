# Task: Parse one simplified CSV record

Implement the following function in `solution.py`:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses a single CSV-style record string into a list of field strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a string, raise `TypeError`.
- Commas separate fields.
  - Example: `"a,b,c"` returns `["a", "b", "c"]`.
- Empty fields are valid.
  - An empty input string represents one empty field: `""` returns `[""]`.
  - Consecutive commas create empty fields: `"a,,b"` returns `["a", "", "b"]`.
  - A trailing comma creates a final empty field: `"a,b,"` returns `["a", "b", ""]`.
- Fields may be unquoted or quoted.
- Unquoted fields:
  - Contain all characters up to the next comma or the end of the string.
  - Preserve whitespace exactly; no trimming is performed.
  - Must not contain a double quote character (`"`). If a double quote appears anywhere in an unquoted field, raise `ValueError`.
- Quoted fields:
  - A quoted field must begin with `"` as the first character of the field.
  - It ends at the next unescaped `"`.
  - Inside a quoted field, commas are part of the field value, not separators.
  - Inside a quoted field, two consecutive double quotes (`""`) represent one literal double quote in the returned field value.
  - A quoted field may be empty: `""""` is invalid, but `"\"\""` as the actual string content `""` represents one empty quoted field and returns `[""]`.
  - Newline characters inside a quoted field are allowed and preserved.
- After the closing quote of a quoted field, the next character must be either a comma or the end of the string.
  - If any other character appears after a closing quote before the next comma/end, raise `ValueError`.
- If the string ends before a quoted field is closed, raise `ValueError`.
- Whitespace has no special meaning.
  - For example, `" a , b "` returns `[" a ", " b "]`.
  - A quote preceded by a space is not the start of a quoted field; it is an invalid quote inside an unquoted field.

## Return value

Return a `list[str]` containing the parsed field values in order.

## Error behavior

Raise:
- `TypeError` if `line` is not a string.
- `ValueError` for malformed CSV according to the rules above.
