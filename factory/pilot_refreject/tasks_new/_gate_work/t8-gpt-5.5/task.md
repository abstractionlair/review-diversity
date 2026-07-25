# Task: Parse a single CSV line

Implement the function:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses one comma-separated-value record and returns the list of fields.

## Behavioral requirements

- `line` must be a `str`. If it is not a `str`, raise `TypeError`.
- The comma character `,` separates fields.
- The empty string represents one empty field:
  - `parse_csv_line("")` must return `[""]`.
- Empty fields are valid:
  - leading commas create leading empty fields,
  - consecutive commas create empty fields between them,
  - trailing commas create trailing empty fields.
- Unquoted fields:
  - contain all characters exactly as written except that commas separate fields,
  - are not stripped or trimmed,
  - may contain spaces,
  - must not contain the double quote character `"`.
- Quoted fields:
  - begin with `"` only when that quote is the first character of the field,
  - end at the next unescaped `"`,
  - may contain commas as literal characters,
  - may be empty,
  - may contain escaped quotes written as two consecutive double quote characters `""`, which become one literal `"` in the returned field.
- After a quoted field is closed, the next character must be either a comma or the end of the input. Any other character after the closing quote is invalid.
- If a double quote appears inside an unquoted field, raise `ValueError`.
- If a quoted field is not closed before the end of the input, raise `ValueError`.
- The function parses exactly one line; no special newline handling or whitespace trimming is required.
