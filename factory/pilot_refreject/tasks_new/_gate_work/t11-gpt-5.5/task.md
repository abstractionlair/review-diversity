# Task: Parse a single delimited text record with CSV-style quotes

Implement the function:

```python
def parse_csv_line(line: str, delimiter: str = ",") -> list[str]:
    ...
```

The function parses one text record into a list of field strings. It is similar to parsing a single CSV line, but the delimiter is configurable.

## Behavioral requirements

### Input validation

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- `delimiter` must be a `str`.
  - If `delimiter` is not a `str`, raise `TypeError`.
- `delimiter` must be exactly one character long.
  - If it is empty or longer than one character, raise `ValueError`.
- `delimiter` must not be the double quote character (`"`).
  - If `delimiter == '"'`, raise `ValueError`.

### Parsing rules

- The return value is a `list[str]`.
- Delimiters separate fields only when they appear outside quoted fields.
- An empty input string represents one empty field:
  - `parse_csv_line("")` returns `[""]`.
- Leading delimiters, trailing delimiters, and consecutive delimiters create empty fields.
  - For example, `",a,,b,"` returns `["", "a", "", "b", ""]`.
- Unquoted fields:
  - Preserve all characters exactly, including spaces.
  - May not contain the double quote character (`"`).
  - If a double quote appears anywhere inside an unquoted field, raise `ValueError`.
- Quoted fields:
  - A field is quoted only if its first character is `"`.
  - The opening and closing quote characters are not included in the returned field value.
  - Delimiters inside a quoted field are treated as literal characters.
  - Two consecutive double quote characters inside a quoted field (`""`) represent one literal double quote character in the returned field.
  - A quoted field may be empty, so `parse_csv_line('""')` returns `[""]`.
- After the closing quote of a quoted field, the next character must be either the delimiter or the end of the line.
  - If any other character appears after a closing quote, including a space, raise `ValueError`.
- If a quoted field starts but no matching closing quote is found, raise `ValueError`.
- Spaces are not special:
  - They are not stripped.
  - A quote preceded by a space is treated as a quote inside an unquoted field and therefore causes `ValueError`.
